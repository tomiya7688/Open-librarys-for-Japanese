"""収録済みの MIDI を音声化し、音声の評価モデルで採点して manifest に記録するツール。

使い方: python3 tools/score_classical_music.py [--work-dir DIR]
  --work-dir 一時ファイルの置き場所。省略時は OS の一時ディレクトリ配下に作る。

流れ:
  1. fluidsynth で各 MIDI を WAV に変換する（General MIDI 音源）。
  2. Meta の Audiobox Aesthetics で各 WAV を採点する（CE・CU・PC・PQ の4軸）。
  3. 結果を manifest の各作品に aesthetics として記録する。

注意:
  - 評価モデルは音声からの推定で、楽曲の良し悪しを保証しない。
  - 採点は manifest の作品だけを対象にする。
"""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "Common" / "original" / "classical_music"
MANIFEST_PATH = DATA_DIR / "manifest.json"
SOUNDFONT = Path("/usr/share/sounds/sf2/FluidR3_GM.sf2")
# 評価する区間の長さ（秒）。全長を一度に読むとメモリ不足になるため、区間ごとに分けて採点する
SEGMENT_SECONDS = 60


# {"責務":{"render_wav":"MIDI を General MIDI 音源で WAV に変換する"},
#  "処理":["fluidsynth の存在を確認する","曲の全体を WAV に書き出す"],
#  "引数":{"midi":"MIDI のパス","wav":"出力する WAV のパス"},
#  "戻り値":{"wav":"出力した WAV のパス"},
#  "エラー":{"RuntimeError":"fluidsynth が無い、または変換に失敗した"},
#  "副作用":{"wav":"WAV ファイルを作成する"}}
def render_wav(midi, wav):
    # fluidsynth が使えるか確認する
    if shutil.which("fluidsynth") is None:
        raise RuntimeError("fluidsynth が見つかりません")
    # 音源を読み込み、曲の全体を WAV に書き出す（-F で出力ファイルを指定）
    cmd = ["fluidsynth", "-ni", "-r", "44100", "-T", "wav", "-F", str(wav), str(SOUNDFONT), str(midi)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=300)
    if result.returncode != 0 or not wav.exists():
        raise RuntimeError(f"WAV の変換に失敗: {result.stderr[-500:]}")
    return wav


# {"責務":{"split_wav":"WAV を指定秒数の区間に分割し、区間ごとの WAV を書き出す"},
#  "処理":["WAV の形式を読む","区間ごとのフレームを読む","区間ごとに同じ形式の WAV を書く"],
#  "引数":{"wav":"分割する WAV のパス","seconds":"1区間の長さ（秒）","out_dir":"区間の WAV を置くフォルダ"},
#  "戻り値":{"segments":"区間の WAV パスの配列（順番どおり）"},
#  "補足":["最後の区間は短くなることがある","区間を分けて採点するのは、全長を一度に読むとメモリ不足になるため"]}
def split_wav(wav, seconds, out_dir):
    import wave
    segments = []
    with wave.open(str(wav), "rb") as src:
        params = src.getparams()
        per_segment = seconds * params.framerate
        index = 0
        # 区間ごとに読み、同じ形式で書き出す
        while True:
            frames = src.readframes(per_segment)
            if not frames:
                break
            out = out_dir / f"{wav.stem}_{index:02d}.wav"
            with wave.open(str(out), "wb") as dst:
                dst.setparams(params)
                dst.writeframes(frames)
            segments.append(out)
            index += 1
    return segments


# {"責務":{"score_wavs":"WAV の一覧を Audiobox Aesthetics で採点し、作品ごとの結果を返す"},
#  "処理":["採点用の JSONL を作る","モデルで推論する","出力を作品順に戻す"],
#  "引数":{"items":"作品IDと WAV パスの組の配列","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"scores":"作品IDから、区間ごとの4軸の辞書の配列へのマップ"},
#  "エラー":{"ImportError":"audiobox_aesthetics が無い"},
#  "補足":["軸は CE（内容の楽しさ）、CU（内容の有用性）、PC（制作の複雑さ）、PQ（制作の品質）"]}
def score_wavs(items, work_dir):
    # 採点対象を JSONL に書き出す
    from audiobox_aesthetics.infer import main_predict
    jsonl = work_dir / "aesthetics_input.jsonl"
    with jsonl.open("w", encoding="utf-8") as f:
        for _, wav in items:
            f.write(json.dumps({"path": str(wav)}) + "\n")
    # 推論の結果を1行ずつ読み、順番に作品へ対応させる
    # 1件ずつ推論して、メモリの使用量を抑える
    outputs = main_predict(str(jsonl), ckpt=None, batch_size=1)
    # 同じ作品の区間は同じキーにまとめて、リストとして返す
    # 件数が合わなければ、位置による対応がずれるため止める
    if len(outputs) != len(items):
        raise RuntimeError(f"採点の件数が一致しません: 入力 {len(items)} 件、出力 {len(outputs)} 件")
    scores = {}
    for (work_id, _), line in zip(items, outputs):
        scores.setdefault(work_id, []).append(json.loads(line))
    return scores


# {"責務":{"summarize_aesthetics":"採点済みの作品に並べ替え用の平均を付け、採点の高い順に並べる"},
#  "処理":["各作品の CE・CU・PQ の平均を aesthetics_mean に記録する","aesthetics_mean の高い順に作品を並べる（採点が無い作品は後ろ）"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "戻り値":{"data":"同じ辞書（作品の並び順と aesthetics_mean を更新済み）"},
#  "副作用":{"data":"作品の aesthetics_mean を追加し、works を並べ替える"},
#  "補足":["PC は制作の複雑さの指標なので平均に含めない"]}
def summarize_aesthetics(data):
    for work in data["works"]:
        scores = work.get("aesthetics")
        if scores:
            work["aesthetics_mean"] = round((scores["CE"] + scores["CU"] + scores["PQ"]) / 3, 3)
    data["works"].sort(key=lambda w: w.get("aesthetics_mean", -1), reverse=True)
    return data


# {"責務":{"main":"収録済みの MIDI を採点し、manifest に結果を記録する"},
#  "処理":["manifest を読む","各作品を WAV に変換する","WAV を採点する","結果を manifest に保存する"],
#  "引数":{},
#  "戻り値":{"exit_code":"0 は成功、1 は失敗"}}
def main():
    parser = argparse.ArgumentParser(description="収録済みの演奏データを音声評価モデルで採点します。")
    parser.add_argument("--work-dir", default=None, help="一時ファイルの置き場所")
    parser.add_argument("--summary-only", action="store_true", help="採点せず、既存の採点から平均と並び順だけを作り直す")
    args = parser.parse_args()

    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if args.summary_only:
        summarize_aesthetics(data)
        MANIFEST_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"並び順を更新: {len(data['works'])} 件")
        return 0
    work_dir = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="aesthetics_"))
    work_dir.mkdir(parents=True, exist_ok=True)

    # 収録済みの MIDI を WAV にし、60秒ごとの区間に分ける
    items = []
    for work in data["works"]:
        midi = DATA_DIR / work["output"]["midi"]
        if not midi.exists():
            continue
        wav = work_dir / f"{work['id']}.wav"
        render_wav(midi, wav)
        for segment in split_wav(wav, SEGMENT_SECONDS, work_dir):
            items.append((work["id"], segment))

    # 区間ごとに採点し、作品ごとに平均を取って manifest に記録する
    segment_scores = score_wavs(items, work_dir)
    for work in data["works"]:
        results = segment_scores.get(work["id"])
        if not results:
            continue
        keys = ("CE", "CU", "PC", "PQ")
        work["aesthetics"] = {k: round(sum(r[k] for r in results) / len(results), 3) for k in keys}
        work["aesthetics"]["segments"] = len(results)
    summarize_aesthetics(data)
    MANIFEST_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"採点: {len(segment_scores)} 件（区間 {len(items)} 件）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
