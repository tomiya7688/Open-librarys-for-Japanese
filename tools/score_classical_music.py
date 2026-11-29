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
# 評価に使う音声の長さ（秒）。全長を一度に読むとメモリ不足になるため先頭だけを使う
CLIP_SECONDS = 60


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
    # 先頭 CLIP_SECONDS 秒だけを残す（メモリ不足の防止）
    clip_wav(wav, CLIP_SECONDS)
    return wav


# {"責務":{"clip_wav":"WAV の先頭だけを残して、評価用の長さに切り詰める"},
#  "処理":["WAV の形式を読む","先頭の指定秒数分のフレームを読む","同じ形式で書き直す"],
#  "引数":{"wav":"切り詰める WAV のパス","seconds":"残す長さ（秒）"},
#  "戻り値":{"wav":"切り詰めた WAV のパス"},
#  "副作用":{"wav":"ファイルを上書きする"}}
def clip_wav(wav, seconds):
    import wave
    # 元の形式を保ったまま、先頭だけを読む
    with wave.open(str(wav), "rb") as src:
        params = src.getparams()
        frames = src.readframes(min(params.nframes, seconds * params.framerate))
    # 同じ形式で書き直す
    with wave.open(str(wav), "wb") as dst:
        dst.setparams(params)
        dst.writeframes(frames)
    return wav


# {"責務":{"score_wavs":"WAV の一覧を Audiobox Aesthetics で採点し、作品ごとの結果を返す"},
#  "処理":["採点用の JSONL を作る","モデルで推論する","出力を作品順に戻す"],
#  "引数":{"items":"作品IDと WAV パスの組の配列","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"scores":"作品IDから4軸の辞書へのマップ"},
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
    scores = {}
    for (work_id, _), line in zip(items, outputs):
        scores[work_id] = json.loads(line)
    return scores


# {"責務":{"main":"収録済みの MIDI を採点し、manifest に結果を記録する"},
#  "処理":["manifest を読む","各作品を WAV に変換する","WAV を採点する","結果を manifest に保存する"],
#  "引数":{},
#  "戻り値":{"exit_code":"0 は成功、1 は失敗"}}
def main():
    parser = argparse.ArgumentParser(description="収録済みの演奏データを音声評価モデルで採点します。")
    parser.add_argument("--work-dir", default=None, help="一時ファイルの置き場所")
    args = parser.parse_args()

    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    work_dir = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="aesthetics_"))
    work_dir.mkdir(parents=True, exist_ok=True)

    # 収録済みの MIDI を WAV にする
    items = []
    for work in data["works"]:
        midi = DATA_DIR / work["output"]["midi"]
        if not midi.exists():
            continue
        wav = work_dir / f"{work['id']}.wav"
        render_wav(midi, wav)
        items.append((work["id"], wav))

    # 評価して manifest に記録する
    scores = score_wavs(items, work_dir)
    for work in data["works"]:
        if work["id"] in scores:
            work["aesthetics"] = scores[work["id"]]
    MANIFEST_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"採点: {len(scores)} 件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
