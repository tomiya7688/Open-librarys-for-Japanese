"""保護期間満了のクラシック作品から演奏データ（MIDI）を作るビルドスクリプト。

使い方: python3 tools/build_classical_music.py [--work ID ...] [--work-dir DIR] [--check]
  --work     省略時は manifest.json の全作品を処理する。指定したIDだけ処理する。
  --work-dir 一時ファイルの置き場所。省略時は OS の一時ディレクトリ配下に作る。
  --check    生成せず、manifest の記載（必須項目・sha256 形式）だけを検査する。

流れ:
  1. 原典（LilyPond ソース）を取得し、manifest の sha256 と一致するか検査する。
  2. LilyPond で MIDI を生成する（楽譜の PDF は作らない）。
  3. 生成した MIDI を Common/original/classical_music/ へ置く。

注意:
  - LilyPond（lilypond コマンド）が必要。標準ライブラリのみを使う。
  - 原典の sha256 が一致しない場合は処理を止める（原典が変わったまま成果物を更新しないため）。
  - 外部通信は原典の取得だけに使う。
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

# 作品マニフェストと成果物の場所（リポジトリルート基準）
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "Common" / "original" / "classical_music"
MANIFEST_PATH = DATA_DIR / "manifest.json"
REQUIRED_KEYS = ("id", "title", "composer", "composer_death_year", "source")
REQUIRED_SOURCE_KEYS = ("url", "sha256", "license")


# {"責務":{"load_manifest":"manifest.json を読み込み、作品の配列を返す"},
#  "処理":["manifest を UTF-8 で開く","JSON として解析する","works 配列を返す"],
#  "引数":{},
#  "戻り値":{"works":"作品情報の辞書の配列"},
#  "エラー":{"FileNotFoundError":"manifest.json が無い","json.JSONDecodeError":"JSON として不正"}}
def load_manifest():
    # manifest を UTF-8 で読む
    with MANIFEST_PATH.open(encoding="utf-8") as f:
        data = json.load(f)
    return data["works"]


# {"責務":{"validate_work":"作品1件の必須項目と sha256 の形式を検査する"},
#  "処理":["必須キーを確認する","source の必須キーを確認する","sha256 を64桁の16進数として確認する"],
#  "引数":{"work":"作品情報の辞書"},
#  "戻り値":{"errors":"問題点の文字列の配列（空なら問題なし）"}}
def validate_work(work):
    # 欠けている必須キーを集める
    errors = []
    for key in REQUIRED_KEYS:
        if key not in work:
            errors.append(f"{work.get('id', '?')}: 必須キー {key} がありません")
    source = work.get("source", {})
    for key in REQUIRED_SOURCE_KEYS:
        if key not in source:
            errors.append(f"{work.get('id', '?')}: source.{key} がありません")
    # sha256 は64桁の16進数であること
    digest = source.get("sha256", "")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
        errors.append(f"{work.get('id', '?')}: sha256 の形式が不正です")
    return errors


# {"責務":{"download_source":"原典を取得し、sha256 が一致するか検査する"},
#  "処理":["URL から原典を取得する","sha256 を計算する","manifest の値と比較する"],
#  "引数":{"url":"原典の URL","expected_sha256":"期待する sha256","dest":"保存先のパス"},
#  "戻り値":{"dest":"検査済みの原典のパス"},
#  "エラー":{"ValueError":"sha256 が一致しない","urllib.error.URLError":"取得に失敗"},
#  "副作用":{"dest":"原典ファイルを作成する"}}
def download_source(url, expected_sha256, dest):
    # 原典を一時的に取得する
    with urllib.request.urlopen(url, timeout=60) as response:
        dest.write_bytes(response.read())
    # 取得したファイルの sha256 を検査する
    actual = hashlib.sha256(dest.read_bytes()).hexdigest()
    if actual != expected_sha256:
        raise ValueError(f"sha256 が一致しません: 期待={expected_sha256} 実際={actual}")
    return dest


# {"責務":{"render_midi":"LilyPond で原典から MIDI を生成する"},
#  "処理":["lilypond を -dno-print-pages -dmidi-extension=mid で実行する","生成された .mid のパスを返す"],
#  "引数":{"source":"原典の .ly のパス","out_prefix":"出力のファイル名（拡張子を除く）"},
#  "戻り値":{"midi_path":"生成された MIDI のパス"},
#  "エラー":{"RuntimeError":"lilypond の実行に失敗、または MIDI が生成されない"},
#  "副作用":{"out_prefix":"MIDI を作成する（PDF は作らない）"}}
def render_midi(source, out_prefix):
    # LilyPond がインストールされているか確認する
    if shutil.which("lilypond") is None:
        raise RuntimeError("lilypond コマンドが見つかりません。LilyPond をインストールしてください")
    # 楽譜の印刷を省き、MIDI だけを生成する
    cmd = [
        "lilypond",
        "-dno-print-pages",
        "-dmidi-extension=mid",
        f"--output={out_prefix}",
        str(source),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    midi_path = Path(f"{out_prefix}.mid")
    if result.returncode != 0 or not midi_path.exists():
        raise RuntimeError(f"MIDI の生成に失敗しました:\n{result.stderr[-2000:]}")
    return midi_path


# {"責務":{"build_work":"作品1件を取得・検査・MIDI生成し、成果物を置く"},
#  "処理":["作品の検査結果を確認する","一時ディレクトリに原典を取得する","MIDI を生成する","成果物を DATA_DIR の作品フォルダへ置く"],
#  "引数":{"work":"作品情報の辞書","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"output":"置いた成果物のパス"},
#  "エラー":{"RuntimeError":"検査や生成に失敗した"},
#  "副作用":{"DATA_DIR":"作品フォルダと MIDI ファイルを作成・上書きする"}}
def build_work(work, work_dir):
    # 検査で問題があれば生成しない
    errors = validate_work(work)
    if errors:
        raise RuntimeError("; ".join(errors))
    # 原典を作業ディレクトリへ取得し、sha256 を確認する
    source_path = work_dir / f"{work['id']}.ly"
    download_source(work["source"]["url"], work["source"]["sha256"], source_path)
    # LilyPond で MIDI を生成する
    midi_path = render_midi(source_path, work_dir / work["id"])
    # 成果物を作品フォルダへ置く
    output_dir = DATA_DIR / work["id"]
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{work['id']}.mid"
    shutil.copyfile(midi_path, output)
    return output


# {"責務":{"main":"コマンドライン引数を解釈し、対象作品をビルドまたは検査する"},
#  "処理":["引数を解析する","manifest を読む","対象作品を選ぶ","--check なら検査だけ行う","そうでなければ作品ごとにビルドする"],
#  "引数":{},
#  "戻り値":{"exit_code":"0は成功、1は失敗"}}
def main():
    parser = argparse.ArgumentParser(description="保護期間満了のクラシック作品から MIDI を作ります。")
    parser.add_argument("--work", action="append", default=[], help="処理する作品ID（複数指定可）")
    parser.add_argument("--work-dir", default=None, help="一時ファイルの置き場所")
    parser.add_argument("--check", action="store_true", help="生成せず manifest だけを検査する")
    args = parser.parse_args()

    works = load_manifest()
    # 指定された ID の作品だけを対象にする
    if args.work:
        selected = [w for w in works if w.get("id") in args.work]
        missing = set(args.work) - {w.get("id") for w in selected}
        if missing:
            print(f"manifest に無い作品ID: {', '.join(sorted(missing))}", file=sys.stderr)
            return 1
    else:
        selected = works

    # 検査だけの指定なら、ここで結果を返す
    if args.check:
        problems = [e for w in selected for e in validate_work(w)]
        for problem in problems:
            print(problem, file=sys.stderr)
        print(f"検査した作品: {len(selected)} 件、問題: {len(problems)} 件")
        return 1 if problems else 0

    # 一時ファイルの置き場所を決める
    work_dir = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="classical_music_"))
    work_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for work in selected:
        try:
            output = build_work(work, work_dir)
            print(f"生成: {output.relative_to(REPO_ROOT)}")
        except (RuntimeError, ValueError, OSError) as error:
            failed += 1
            print(f"失敗: {work.get('id', '?')}: {error}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
