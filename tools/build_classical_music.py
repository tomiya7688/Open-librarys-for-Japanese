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
  - LilyPond（lilypond コマンド）が必要。Python は PyYAML（yaml）・mido・defusedxml を使う。
  - 原典の sha256 が一致しない場合は処理を止める（原典が変わったまま成果物を更新しないため）。
  - 外部通信は原典の取得だけに使う。
"""

import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# 作品マニフェストと成果物の場所（リポジトリルート基準）
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "Common" / "original" / "classical_music"
MANIFEST_PATH = DATA_DIR / "manifest.json"
REQUIRED_KEYS = ("id", "title", "composer", "composer_death_year", "source")
REQUIRED_SOURCE_KEYS = ("url", "sha256", "license")
MUTOPIA_FTP = "https://www.mutopiaproject.org/ftp/"
# 没年がこの年以前の作曲者だけを対象にする（没後70年を過ぎる目安の安全側の年）
DEATH_YEAR_CUTOFF = 1955
# 1回の発見で追加する作品数の上限
DISCOVER_LIMIT = 60
# 権利区分ごとの表示文言（manifest の license に入れる）
LICENSE_TEXT = {
    "PD": "Mutopia Project の表示では Public Domain（組版者による公開）",
    "CC-BY": "Mutopia Project の表示では Creative Commons Attribution（帰属表示が必要。派生にも同じ表示を残す）",
    "CC0": "OpenScore Lieder の表示では CC0（権利を放棄。表示は必須ではない）",
}
# OpenScore Lieder（CC0）の取得元。楽譜は MuseScore の XML（.mscx）で、MuseScore を使わず変換する
OPENSCORE_RAW = "https://raw.githubusercontent.com/OpenScore/Lieder/main/"
OPENSCORE_SITE = "OpenScore Lieder（MuseScore 形式の楽譜。CC0）"


# {"責務":{"load_manifest_data":"manifest.json を読み込み、manifest 全体の辞書を返す"},
#  "処理":["manifest を UTF-8 で開く","JSON として解析する","manifest 全体の辞書を返す"],
#  "引数":{},
#  "戻り値":{"data":"manifest 全体の辞書（works・failed などを含む）"},
#  "エラー":{"FileNotFoundError":"manifest.json が無い","json.JSONDecodeError":"JSON として不正"}}
def load_manifest_data():
    # manifest 全体を UTF-8 で読む
    with MANIFEST_PATH.open(encoding="utf-8") as f:
        return json.load(f)


# {"責務":{"save_manifest_data":"manifest 全体を UTF-8・整形済みの JSON として書き戻す"},
#  "処理":["作品の並びをそのまま保つ","インデント2で JSON を書く","日本語をエスケープせずに書く"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "副作用":{"MANIFEST_PATH":"manifest.json を上書きする"}}
def save_manifest_data(data):
    # 日本語を残したまま書き戻す
    with MANIFEST_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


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
    if actual != expected_sha256.lower():
        raise ValueError(f"sha256 が一致しません: 期待={expected_sha256} 実際={actual}")
    return dest


# {"責務":{"upgrade_lilypond_syntax":"convert-ly で古い LilyPond 記法を現在のバージョンの記法へ変換する"},
#  "処理":["convert-ly が使えるか確認する","convert-ly -e でファイルを直接変換する","変換の終了コードを確認する"],
#  "引数":{"source":"変換する .ly ファイルのパス"},
#  "戻り値":{"converted":"変換を実行できた場合は True"},
#  "エラー":{"RuntimeError":"convert-ly が無い、または変換に失敗した"},
#  "副作用":{"source":"ファイルを新しい記法に書き換える（派生ファイルに対してのみ呼ぶ）"},
#  "補足":["原典の sha256 は変換前の内容で検査済みであること","convert-ly は LilyPond に同梱される公式の変換ツール"]}
def upgrade_lilypond_syntax(source):
    # convert-ly が無ければ変換できない
    if shutil.which("convert-ly") is None:
        raise RuntimeError("convert-ly コマンドが見つかりません")
    result = subprocess.run(["convert-ly", "-e", str(source)], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"convert-ly に失敗しました:\n{result.stderr[-1000:]}")
    return True


# {"責務":{"strip_layout_blocks":"\\paper と \\layout のブロックを取り除く（MIDI の生成に体裁の定義は不要）"},
#  "処理":["\\paper または \\layout の直後の波括弧を探す","対応する閉じ括弧までを数えて範囲を決める","その範囲を削除する"],
#  "引数":{"text":"LilyPond ソースの全文","names":"除くブロック名の配列（paper・layout・header など）"},
#  "戻り値":{"text":"ブロックを除いたソース","count":"除いたブロックの数"},
#  "補足":["\\midi ブロックと音楽の記述は残す","文字列リテラル内の括弧は数えない","既定は \\paper と \\layout のみ"]}
def strip_layout_blocks(text, names=("paper", "layout")):
    # 除く対象のブロックを左から順に探して削除する
    count = 0
    pattern = re.compile(r"\\(" + "|".join(names) + r")\s*\{")
    while True:
        match = pattern.search(text)
        if not match:
            break
        # 開き括弧から対応する閉じ括弧までを数える
        depth = 0
        in_string = False
        end = None
        for i in range(match.end() - 1, len(text)):
            ch = text[i]
            if ch == '"':
                in_string = not in_string
            elif not in_string:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        if end is None:
            break
        text = text[:match.start()] + text[end:]
        count += 1
    return text, count


# {"責務":{"merge_midi":"番号順に並んだ複数の MIDI を、時間順に連結して1つの MIDI にする"},
#  "処理":["各 MIDI の全トラックを絶対時刻のイベントに変換する","前の曲の終わりから次の曲を続けて配置する","トラックごとに時刻順へ並べ直して保存する"],
#  "引数":{"paths":"連結する MIDI のパスの配列（順番どおりに連結する）","out":"出力する MIDI のパス"},
#  "戻り値":{"out":"出力した MIDI のパス"},
#  "エラー":{"RuntimeError":"分解能やトラック数が違い、連結できない"},
#  "副作用":{"out":"MIDI ファイルを作成する"},
#  "補足":["LilyPond は同じ分解能・同じトラック構成で出力するため、その前提で連結する","各曲の終わりには余白を入れない"]}
def merge_midi(paths, out):
    import mido
    files = [mido.MidiFile(str(p)) for p in paths]
    # 分解能とトラック数が揃っていなければ、時刻を正しく連結できない
    if len({f.ticks_per_beat for f in files}) != 1 or len({len(f.tracks) for f in files}) != 1:
        raise RuntimeError("MIDI の分解能またはトラック数が揃わず、連結できません")
    merged = mido.MidiFile(type=1, ticks_per_beat=files[0].ticks_per_beat)
    # 各曲の長さ（最も長いトラックの合計）を求める
    lengths = [max(sum(m.time for m in track) for track in f.tracks) for f in files]
    for index in range(len(files[0].tracks)):
        events = []
        offset = 0
        for f, length in zip(files, lengths):
            now = 0
            for msg in f.tracks[index]:
                now += msg.time
                # 各曲の終端マーカーは、連結後には不要なので除く
                if msg.type != "end_of_track":
                    events.append((offset + now, msg))
            offset += length
        # 時刻順に並べ直し、差分の時間に戻す（同時刻は入力の順を保つ）
        track = mido.MidiTrack()
        previous = 0
        for when, msg in sorted(events, key=lambda e: e[0]):
            track.append(msg.copy(time=when - previous))
            previous = when
        track.append(mido.MetaMessage("end_of_track", time=0))
        merged.tracks.append(track)
    merged.save(str(out))
    return out


# {"責務":{"render_midi":"LilyPond で原典から MIDI を生成する"},
#  "処理":["lilypond を -dno-print-pages -dmidi-extension=mid で実行する","\\score ごとの番号付き MIDI があれば番号順に連結する","生成された .mid のパスを返す"],
#  "引数":{"source":"原典の .ly のパス","out_prefix":"出力のファイル名（拡張子を除く）"},
#  "戻り値":{"midi_path":"生成された MIDI のパス","merged":"連結した番号付き MIDI の名前の配列（連結しなければ空）"},
#  "エラー":{"RuntimeError":"lilypond の実行に失敗、または MIDI が生成されない"},
#  "副作用":{"out_prefix":"MIDI を作成する（PDF は作らない）。番号付きの MIDI が複数あれば連結した MIDI を作る"}}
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
    if result.returncode != 0:
        raise RuntimeError(f"MIDI の生成に失敗しました:\n{result.stderr[-2000:]}")
    prefix = Path(out_prefix)
    midi_path = Path(f"{out_prefix}.mid")
    # \score ごとに「<prefix>-2.mid」「<prefix>-2-1.mid」のような番号付きの MIDI ができることがある。
    # 番号を数の並びとして比べ、原典の \score の順（楽章の順）に連結する
    numbered = [
        p for p in prefix.parent.glob(f"{prefix.name}-*.mid")
        if re.fullmatch(re.escape(prefix.name) + r"-\d+(-\d+)*\.mid", p.name)
    ]
    if numbered:
        # {"責務":{"order":"番号付き MIDI の名前から数の並びを取り出し、並べ替えの鍵にする"},
        #  "処理":["接頭辞より後ろの部分を取り出す","その中の数字をすべて整数にする","整数の組を返す"],
        #  "引数":{"path":"番号付き MIDI のパス"},
        #  "戻り値":{"key":"数の並びの組（例: (2, 1) ）"}}
        def order(path):
            # 接頭辞より後ろの数字列を順に整数にして組にする
            return tuple(int(n) for n in re.findall(r"\d+", path.name[len(prefix.name):]))
        ordered = sorted(numbered, key=order)
        merge_midi(ordered, midi_path)
        return midi_path, [p.name for p in ordered]
    if not midi_path.exists():
        raise RuntimeError("MIDI が生成されませんでした")
    return midi_path, []


# 印刷用ブロックを除く再試行の段階（順に試す）
PRINT_BLOCK_STAGES = [
    ("\\paper と \\layout", ("paper", "layout")),
    ("\\header・\\paper・\\layout", ("header", "paper", "layout")),
]


# {"責務":{"build_openscore_work":"OpenScore Lieder の .mscx を取得し、MuseScore を使わず MIDI にして成果物を置く"},
#  "処理":["原典の .mscx を取得し sha256 を確認する","tools/mscx_to_midi.py で MIDI にする","成果物を作品フォルダへ置く"],
#  "引数":{"work":"作品情報の辞書","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"output":"置いた成果物のパス"},
#  "エラー":{"RuntimeError":"変換に失敗した","ValueError":"楽譜の構造が読めない"},
#  "副作用":{"DATA_DIR":"作品フォルダと MIDI ファイルを作成・上書きする","work":"source.normalized を設定する"}}
def build_openscore_work(work, work_dir):
    import mscx_to_midi
    source_path = work_dir / f"{work['id']}.mscx"
    download_source(work["source"]["url"], work["source"]["sha256"], source_path)
    midi_path = mscx_to_midi.mscx_to_midi(source_path, work_dir / f"{work['id']}.mid")
    work["source"]["normalized"] = ["MuseScore の XML を直接読んで MIDI に変換（くり返し・かっこを展開し、入れ子を含む）"]
    output_dir = DATA_DIR / work["id"]
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{work['id']}.mid"
    shutil.copyfile(midi_path, output)
    return output


# {"責務":{"build_work":"作品1件を取得・検査・MIDI生成し、成果物を置く"},
#  "処理":["作品の検査結果を確認する","一時ディレクトリに原典を取得する","MIDI を生成する","成果物を DATA_DIR の作品フォルダへ置く"],
#  "引数":{"work":"作品情報の辞書","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"output":"置いた成果物のパス"},
#  "エラー":{"RuntimeError":"検査や生成に失敗した"},
#  "副作用":{"DATA_DIR":"作品フォルダと MIDI ファイルを作成・上書きする","work":"source.normalized（と変換の記録）を追記する"}}
def build_work(work, work_dir):
    # 検査で問題があれば生成しない
    errors = validate_work(work)
    if errors:
        raise RuntimeError("; ".join(errors))
    # OpenScore Lieder の楽譜は MuseScore の XML から直接変換する
    if work["source"].get("format") == "mscx":
        return build_openscore_work(work, work_dir)
    # 原典を作業ディレクトリへ取得し、sha256 を確認する
    source_path = work_dir / f"{work['id']}.ly"
    download_source(work["source"]["url"], work["source"]["sha256"], source_path)
    # 古い書き方を直した派生ファイルから MIDI を生成する（原典の sha256 は検査済み）
    render_path = work_dir / f"{work['id']}_conv.ly"
    shutil.copyfile(source_path, render_path)
    # 古い記法を convert-ly で直した派生ファイルから MIDI を生成する
    upgrade_lilypond_syntax(render_path)
    work["source"]["normalized"] = ["convert-ly で古い記法を変換（LilyPond 2.24 系）"]
    try:
        midi_path, merged = render_midi(render_path, work_dir / work["id"])
    except RuntimeError as first_error:
        # 印刷用のブロックの誤りは MIDI に不要なので、段階的に除いて再試行する
        # 1段目は \paper と \layout、2段目は \header も除く
        midi_path, merged = None, []
        for label, names in PRINT_BLOCK_STAGES:
            stripped, count = strip_layout_blocks(render_path.read_text(encoding="utf-8", errors="replace"), names)
            if count == 0:
                continue
            render_path.write_text(stripped, encoding="utf-8")
            try:
                midi_path, merged = render_midi(render_path, work_dir / work["id"])
            except RuntimeError:
                continue
            work["source"]["normalized"].append(f"{label} を {count} 件除去（MIDI には不要）")
            break
        if midi_path is None:
            raise first_error
    if merged:
        work["source"]["normalized"].append(
            f"\\score ごとの MIDI {len(merged)} 件を番号順に連結（{', '.join(merged)}）"
        )
    # 成果物を作品フォルダへ置く
    output_dir = DATA_DIR / work["id"]
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{work['id']}.mid"
    shutil.copyfile(midi_path, output)
    return output


# {"責務":{"list_directory":"Mutopia のFTPディレクトリ一覧から、子のエントリ名を取り出す"},
#  "処理":["ディレクトリ URL を取得する","href を取り出す","ソート用の列（?C=）と親ディレクトリを除く"],
#  "引数":{"url":"ディレクトリの URL（末尾に / を付ける）"},
#  "戻り値":{"names":"子のエントリ名の配列（ディレクトリは末尾に / を付ける）"},
#  "エラー":{"urllib.error.URLError":"取得に失敗した"}}
def list_directory(url):
    # ディレクトリの HTML を取得する
    with urllib.request.urlopen(url, timeout=60) as response:
        html = response.read().decode("utf-8", errors="replace")
    names = []
    for href in re.findall(r'href="([^"]+)"', html):
        # ソート指定と親ディレクトリは対象外
        if href.startswith("?") or href.startswith("/") or href == "../":
            continue
        names.append(href)
    return names


# {"責務":{"license_code":"ヘッダーの権利表記から、再配布に使える区分を決める（PD・CC-BY・空）"},
#  "処理":["Public Domain の表記があれば PD とする","CC-BY の表記で、SA・NC・ND の制限が無ければ CC-BY とする","どちらでもなければ空を返す"],
#  "引数":{"header":"LilyPond ソースのヘッダー部分"},
#  "戻り値":{"code":"PD・CC-BY・空文字のいずれか"},
#  "補足":["SA（継承）・NC（非営利）・ND（改変禁止）の付いたものは、配布と派生の条件が合わないため除外する"]}
def license_code(header):
    text = header.lower()
    restricted = any(word in text for word in ("sharealike", "share-alike", "noncommercial", "noderivative", "by-sa", "by-nc", "by-nd"))
    # 制限付きの CC 表記と PD の表記が両方あれば、権利が曖昧なので採らない
    if restricted and ("creative commons" in text or "licenses/" in text):
        return ""
    if "public domain" in text:
        return "PD"
    # CC-BY の表記があり、制限（SA・NC・ND）が無いものだけを採る
    if ("creative commons attribution" in text or "licenses/by/" in text) and not restricted:
        return "CC-BY"
    return ""


# {"責務":{"parse_header":"LilyPond ソースのヘッダーから作品情報と権利表記を取り出す"},
#  "処理":["\\paper または \\score より前をヘッダーとみなす","title・opus・composer を取り出す","composer から没年を取り出す","Public Domain の表記があるかを確認する"],
#  "引数":{"text":"LilyPond ソースの全文"},
#  "戻り値":{"info":"title・opus・composer・death_year・public_domain を含む辞書"}}
def parse_header(text):
    # ヘッダーの範囲を決める（楽譜本体の前まで）
    cut = len(text)
    for marker in ("\\paper", "\\score"):
        index = text.find(marker)
        if index != -1:
            cut = min(cut, index)
    header = text[:cut]

    # {"責務":{"field":"ヘッダー内で name = 引用符付きの値 の形の項目を探し、値を取り出す"},
    #  "処理":["name を含む代入行を正規表現で探す","最初の引用符の中の文字列を返す","見つからなければ空文字を返す"],
    #  "引数":{"name":"取り出す項目名（title・opus・composer など）"},
    #  "戻り値":{"value":"項目の値（無ければ空文字）"}}
    def field(name):
        # name の代入行から最初の値を返す
        match = re.search(rf'^\s*{name}\s*=\s*"([^"]*)"', header, re.M)
        return match.group(1) if match else ""

    # composer の「(1685-1750)」から没年を取り出す
    death = re.search(r"\(\s*(\d{4})\s*[-–]\s*(\d{4})\s*\)", field("composer"))
    return {
        "title": field("title"),
        "opus": field("opus"),
        "composer": re.sub(r"\s*\(.*?\)\s*$", "", field("composer")),
        "death_year": int(death.group(2)) if death else None,
        "public_domain": "public domain" in header.lower(),
        "license_code": license_code(header),
    }


# {"責務":{"make_work_id":"作曲者フォルダ名と作品フォルダ名から、安全な作品IDを作る"},
#  "処理":["2つの名前を連結する","英小文字・数字以外を _ に置き換える","連続する _ をまとめる"],
#  "引数":{"composer_dir":"作曲者フォルダ名","work_dir":"作品フォルダ名"},
#  "戻り値":{"work_id":"作品ID"}}
def make_work_id(composer_dir, work_dir):
    # 2つの名前を連結して小文字にする
    raw = f"{composer_dir}_{work_dir}".lower()
    # 英小文字と数字以外を _ に置き換える
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]", "_", raw)).strip("_")


# {"責務":{"discover_works":"Mutopia から PD 作品を探し、作品数の少ない作曲者から順に manifest 用の情報を集める"},
#  "処理":["作曲者フォルダを一覧する","各作曲者の作品数を数えて少ない順に並べる","作品ごとに .ly を取得してヘッダーを読む","没年が基準以下で Public Domain の作品だけを採用する","上限件数に達したら止める"],
#  "引数":{"limit":"採用する作品数の上限","existing_ids":"既に manifest にある作品ID の集合（重複を避ける）"},
#  "戻り値":{"works":"manifest の works に追加できる作品情報の配列"},
#  "エラー":{"urllib.error.URLError":"一覧または原典の取得に失敗した（その作品は飛ばす）"},
#  "副作用":{"DATA_DIR":"なし（取得したファイルは一時ディレクトリに置く）"},
#  "補足":["作品数の少ない作曲者から探すのは、珍しい作品を優先するための目安","作品の取得に失敗したものは飛ばして続ける"]}
def discover_works(limit, existing_ids, work_dir, success_composers, failed_composers):
    # 作曲者フォルダを一覧し、作品数を数える
    composers = [name.rstrip("/") for name in list_directory(MUTOPIA_FTP) if name.endswith("/")]
    counted = []
    for composer in composers:
        try:
            works = [n.rstrip("/") for n in list_directory(f"{MUTOPIA_FTP}{composer}/") if n.endswith("/")]
        except urllib.error.URLError:
            continue
        counted.append((len(works), composer, works))
    # {"責務":{"tier":"作曲者を調べる優先度（0が最優先）を返す"},
    #  "処理":["実績のある作曲者なら0を返す","失敗のみの作曲者なら2を返す","それ以外は1を返す"],
    #  "引数":{"composer":"作曲者フォルダ名"},
    #  "戻り値":{"tier":"優先度の整数（0・1・2のいずれか）"}}
    def tier(composer):
        # 実績・失敗の記録から優先度を決める
        if composer in success_composers:
            return 0
        if composer in failed_composers:
            return 2
        return 1
    # 実績のある作曲者を先に、次に未試行、最後に失敗のみの作曲者を調べる（同じ階層内は作品数の少ない順）
    counted.sort(key=lambda item: (tier(item[1]), item[0], item[1]))

    found = []
    for _, composer, works in counted:
        for work in works:
            if len(found) >= limit:
                return found
            # 作品フォルダ内の最初の .ly を探す
            try:
                files = list_directory(f"{MUTOPIA_FTP}{composer}/{work}/")
            except urllib.error.URLError:
                continue
            ly_files = [f for f in files if f.endswith(".ly") and not f.startswith("?")]
            if not ly_files:
                continue
            ly_name = ly_files[0]
            work_id = make_work_id(composer, work)
            if work_id in existing_ids:
                continue
            url = f"{MUTOPIA_FTP}{composer}/{work}/{ly_name}"
            # 原典を取得してヘッダーを読む
            try:
                with urllib.request.urlopen(url, timeout=60) as response:
                    data = response.read()
            except urllib.error.URLError:
                continue
            info = parse_header(data.decode("utf-8", errors="replace"))
            # 没年が基準以下で Public Domain の作品だけを採用する
            if info["death_year"] is None or info["death_year"] > DEATH_YEAR_CUTOFF or not info["license_code"]:
                continue
            found.append({
                "id": work_id,
                "title": info["title"] or work,
                "opus": info["opus"],
                "composer": info["composer"],
                "composer_death_year": info["death_year"],
                "source": {
                    "url": url,
                    "composer_dir": composer,
                    "work_dir": work,
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "license": LICENSE_TEXT[info["license_code"]],
                    "license_code": info["license_code"],
                    "site": "Mutopia Project",
                },
                "output": {"midi": f"{work_id}/{work_id}.mid", "tool": "LilyPond（MIDI 出力）"},
                "generated_on": "",
            })
    return found


# {"責務":{"requeue_failed":"失敗記録の作品を原典から取り直し、権利と没年を確認して作品一覧へ戻す"},
#  "処理":["失敗記録ごとに原典 URL を取得する","ヘッダーから没年と権利区分を読む","条件を満たす作品は作品一覧へ戻し、失敗記録から消す"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "戻り値":{"moved":"作品一覧へ戻した件数"},
#  "エラー":{"urllib.error.URLError":"取得に失敗した作品は飛ばす"},
#  "副作用":{"data":"works に作品を追加し、failed から消す"},
#  "補足":["sha256 は再取得した原典の値を記録する（取得時点の内容を固定するため）"]}
def requeue_failed(data):
    moved = 0
    for work_id, record in list(data.get("failed", {}).items()):
        # URL を持つ記録だけを対象にする（古い文字列の記録は対象外）
        if not isinstance(record, dict) or not record.get("url"):
            continue
        try:
            with urllib.request.urlopen(record["url"], timeout=60) as response:
                body = response.read()
        except urllib.error.URLError:
            continue
        info = parse_header(body.decode("utf-8", errors="replace"))
        if info["death_year"] is None or info["death_year"] > DEATH_YEAR_CUTOFF or not info["license_code"]:
            continue
        data["works"].append({
            "id": work_id,
            "title": info["title"] or work_id,
            "opus": info["opus"],
            "composer": info["composer"],
            "composer_death_year": info["death_year"],
            "source": {
                "url": record["url"],
                "composer_dir": record.get("composer_dir", ""),
                "sha256": hashlib.sha256(body).hexdigest(),
                "license": LICENSE_TEXT[info["license_code"]],
                "license_code": info["license_code"],
                "site": "Mutopia Project",
            },
            "output": {"midi": f"{work_id}/{work_id}.mid", "tool": "LilyPond（MIDI 出力）"},
            "generated_on": "",
        })
        del data["failed"][work_id]
        moved += 1
    return moved


# {"責務":{"openscore_index":"OpenScore Lieder の楽譜一覧と作曲者の没年を取得する"},
#  "処理":["corpus_conversion.json から楽譜の一覧を読む","composers.yaml から作曲者の没年を読む","作曲者フォルダごとに没年をつける"],
#  "引数":{"work_dir":"取得したファイルを置く一時フォルダ"},
#  "戻り値":{"scores":"楽譜の辞書の配列（path・composer_path・stem・died）"},
#  "エラー":{"urllib.error.URLError":"取得に失敗した"},
#  "補足":["楽譜の一覧の 'in' は ../scores/ から始まるので、その接頭辞を外して scores/ の下の相対パスにする"]}
def openscore_index(work_dir):
    import yaml
    listing = work_dir / "openscore_corpus.json"
    composers = work_dir / "openscore_composers.yaml"
    for url, dest in ((OPENSCORE_RAW + "data/corpus_conversion.json", listing),
                      (OPENSCORE_RAW + "data/composers.yaml", composers)):
        if not dest.exists():
            with urllib.request.urlopen(url, timeout=120) as response:
                dest.write_bytes(response.read())
    entries = json.loads(listing.read_text(encoding="utf-8"))
    by_path = {}
    for key, value in yaml.safe_load(composers.read_text(encoding="utf-8")).items():
        if isinstance(value, dict) and value.get("path"):
            by_path[value["path"]] = value.get("died")
    scores = []
    for entry in entries:
        # 楽譜の相対パス（scores/ の下）を取り出す
        path = entry["in"].removeprefix("../scores/")
        if not path.endswith(".mscx"):
            continue
        composer_path = path.split("/")[0]
        scores.append({
            "path": path,
            "composer_path": composer_path,
            "stem": Path(path).stem,
            "died": by_path.get(composer_path),
        })
    return scores


# {"責務":{"discover_openscore":"OpenScore Lieder から没年が基準以下の楽譜を選び、作品として取り込む"},
#  "処理":["楽譜の一覧と没年を読む","没年が基準以下で、まだ manifest に無い楽譜を選ぶ","楽譜を取得して sha256 と作品名を記録する"],
#  "引数":{"limit":"取り込む上限","existing":"既存の作品ID（重複を避ける）","failed":"失敗記録の作品ID","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"found":"作品の辞書の配列"},
#  "エラー":{"urllib.error.URLError":"取得に失敗した楽譜は飛ばす"}}
def discover_openscore(limit, existing, failed, work_dir):
    found = []
    for score in openscore_index(work_dir):
        if len(found) >= limit:
            break
        if score["died"] is None or score["died"] > DEATH_YEAR_CUTOFF:
            continue
        work_id = "os_" + re.sub(r"[^a-z0-9]+", "_", score["composer_path"].lower()).strip("_") + "_" + score["stem"].lower()
        if work_id in existing or work_id in failed:
            continue
        url = OPENSCORE_RAW + "scores/" + urllib.parse.quote(score["path"])
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                body = response.read()
        except urllib.error.URLError:
            continue
        title = Path(score["path"]).parent.name.replace("_", " ") or score["stem"]
        found.append({
            "id": work_id,
            "title": title,
            "opus": "",
            "composer": score["composer_path"].replace(",_", ", ").replace("_", " "),
            "composer_death_year": score["died"],
            "source": {
                "url": url,
                "sha256": hashlib.sha256(body).hexdigest(),
                "format": "mscx",
                "license": LICENSE_TEXT["CC0"],
                "license_code": "CC0",
                "site": OPENSCORE_SITE,
                "composer_dir": score["composer_path"],
            },
            "output": {"midi": f"{work_id}/{work_id}.mid", "tool": "MuseScore 形式を直接変換（tools/mscx_to_midi.py）"},
            "generated_on": "",
        })
    return found


# {"責務":{"write_attribution":"manifest の作品から、作品ごとの帰属表示（ATTRIBUTION.md）を生成する"},
#  "処理":["生成済みの作品だけを対象にする","権利区分ごとに作品ID・作品名・作曲者・取得元を書く","CC-BY の作品には帰属表示の必要を明記する"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "戻り値":{"path":"書き出した ATTRIBUTION.md のパス"},
#  "副作用":{"ATTRIBUTION.md":"帰属表示のファイルを作成・上書きする"}}
def write_attribution(data):
    # 生成済みの作品だけを対象にする
    works = [w for w in data["works"] if (DATA_DIR / w["output"]["midi"]).exists()]
    lines = [
        "# 帰属表示（自動生成）",
        "",
        "このファイルは `tools/build_classical_music.py --attribution` が manifest から生成します。手で編集しないでください。",
        "",
        "| 作品ID | 作品 | 作曲者 | 権利 | 取得元 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for w in works:
        code = w["source"].get("license_code", "PD")
        title = w["title"] + (f"（{w['opus']}）" if w.get("opus") else "")
        lines.append(f"| {w['id']} | {title} | {w['composer']} | {code} | {w['source']['url']} |")
    cc_by = [w for w in works if w["source"].get("license_code") == "CC-BY"]
    lines += ["", f"CC-BY の作品は {len(cc_by)} 件です。利用するときは、Mutopia Project と上の取得元を表示してください。改変や派生にも同じ表示を残してください。"]
    path = DATA_DIR / "ATTRIBUTION.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


# {"責務":{"write_readme":"manifest の生成済み作品から、一覧 README の表だけを作り直す"},
#  "処理":["生成済みの作品を manifest の順（採点の高い順）に並べる","権利区分を license_code または license の文言から求める","表の行を作り、一覧の節だけを差し替える"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "戻り値":{"path":"書き換えた README のパス"},
#  "エラー":{"ValueError":"README に「## 一覧」「## 使い方」の節が見つからない"},
#  "副作用":{"README":"一覧の節を書き換える（それ以外の節は変えない）"},
#  "補足":["採点が無い作品は採点の欄に「-」を書く"]}
def write_readme(data):
    path = DATA_DIR / "README.md"
    works = [w for w in data["works"] if (DATA_DIR / w["output"]["midi"]).exists()]
    rows = [
        "| 作品ID | 作品 | 作曲者 | 権利 | 採点（平均） | 形式 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for w in works:
        source = w.get("source", {})
        # 権利区分: 新しい記録は license_code を持ち、古い記録は文言から引き当てる
        # 文言には原典の版などの注記が続くことがあるため、標準文言を含むかで引き当てる
        rights = source.get("license_code") or next(
            (code for code, text in LICENSE_TEXT.items() if text in source.get("license", "")), "不明"
        )
        score = w.get("aesthetics_mean")
        score_text = str(round(score, 3)) if isinstance(score, (int, float)) else "-"
        # 作品名の後ろに opus（作品番号や年代）があれば括弧で添える
        title = f"{w['title']}（{w['opus']}）" if w.get("opus") else w["title"]
        rows.append(
            f"| {w['id']} | {title} | {w['composer']}（没 {w['composer_death_year']}） "
            f"| {rights} | {score_text} | MIDI |"
        )
    text = path.read_text(encoding="utf-8")
    # 一覧の節（見出しから次の見出しまで）だけを差し替える
    pattern = re.compile(r"(## 一覧\n\n).*?(\n## 使い方)", re.DOTALL)
    if not pattern.search(text):
        raise ValueError("README に「## 一覧」の節が見つかりません")
    text = pattern.sub(lambda m: m.group(1) + "\n".join(rows) + "\n" + m.group(2), text, count=1)
    path.write_text(text, encoding="utf-8")
    return path


# {"責務":{"main":"コマンドライン引数を解釈し、対象作品をビルドまたは検査する"},
#  "処理":["引数を解析する","manifest を読む","対象作品を選ぶ","--check なら検査だけ行う","そうでなければ作品ごとにビルドする"],
#  "引数":{},
#  "戻り値":{"exit_code":"0は成功、1は失敗"}}
def main():
    parser = argparse.ArgumentParser(description="保護期間満了のクラシック作品から MIDI を作ります。")
    parser.add_argument("--work", action="append", default=[], help="処理する作品ID（複数指定可）")
    parser.add_argument("--work-dir", default=None, help="一時ファイルの置き場所")
    parser.add_argument("--check", action="store_true", help="生成せず manifest だけを検査する")
    parser.add_argument("--discover", type=int, default=0, help="Mutopia から作品を探して manifest に追加する件数")
    parser.add_argument("--attribution", action="store_true", help="帰属表示（ATTRIBUTION.md）だけを生成する")
    parser.add_argument("--readme", action="store_true", help="一覧 README の表だけを作り直す")
    parser.add_argument("--openscore", type=int, default=0, help="OpenScore Lieder から没年が基準以下の楽譜を取り込む件数")
    parser.add_argument("--retry-failed", action="store_true", help="失敗記録の作品を取り直して、体裁を除いて再ビルドする")
    args = parser.parse_args()

    data = load_manifest_data()
    # 失敗記録の作品を作品一覧へ戻す（その後は通常のビルドで生成する）
    if args.retry_failed:
        print(f"再試行の対象へ戻した件数: {requeue_failed(data)}")
    works = data["works"]

    # 帰属表示の生成だけを行う
    if args.attribution:
        path = write_attribution(data)
        print(f"生成: {path.relative_to(REPO_ROOT)}")
        return 0

    # 一覧 README の表だけを作り直す
    if args.readme:
        path = write_readme(data)
        print(f"生成: {path.relative_to(REPO_ROOT)}")
        return 0

    # OpenScore Lieder の楽譜を manifest に追加して保存する
    if args.openscore:
        work_dir = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="openscore_"))
        work_dir.mkdir(parents=True, exist_ok=True)
        existing = {w["id"] for w in works}
        found = discover_openscore(args.openscore, existing, set(data.get("failed", {})), work_dir)
        works.extend(found)
        save_manifest_data(data)
        print(f"追加: {len(found)} 件（manifest の合計: {len(works)} 件）")
        return 0

    # 発見モード: 新しい作品を manifest に追加して保存する
    if args.discover:
        work_dir = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="classical_discover_"))
        work_dir.mkdir(parents=True, exist_ok=True)
        # 既存の作品と、過去に失敗した作品は再発見しない
        existing = {w["id"] for w in works} | set(data.get("failed", {}))
        # 実績のある作曲者と、失敗のみの作曲者を履歴から求める
        success_composers = {w["source"].get("composer_dir") for w in works}
        failed_composers = {f.get("composer_dir") for f in data.get("failed", {}).values() if isinstance(f, dict)}
        found = discover_works(min(args.discover, DISCOVER_LIMIT), existing, work_dir,
                               success_composers, failed_composers)
        works.extend(found)
        save_manifest_data(data)
        print(f"追加: {len(found)} 件（manifest の合計: {len(works)} 件）")
        return 0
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
        # 既に成果物がある作品は再ビルドしない（--work で指定された場合は除く）
        if not args.work and (DATA_DIR / work["output"]["midi"]).exists():
            continue
        try:
            output = build_work(work, work_dir)
            # 生成日を manifest に記録し、以前の失敗記録を消す
            work["generated_on"] = datetime.date.today().isoformat()
            data.get("failed", {}).pop(work["id"], None)
            print(f"生成: {output.relative_to(REPO_ROOT)}")
        except Exception as error:  # 壊れた原典（XML の欠け等）でも、他の作品の処理を止めない
            failed += 1
            # 失敗理由の先頭行を manifest の failed に残す（次回の発見で除外する）
            reason = str(error).strip().splitlines()[0][:200] if str(error).strip() else "不明"
            # 再試行できるように原典の URL と作曲者フォルダも残す
            data.setdefault("failed", {})[work["id"]] = {
                "reason": reason,
                "url": work.get("source", {}).get("url", ""),
                "composer_dir": work.get("source", {}).get("composer_dir", ""),
            }
            print(f"失敗: {work.get('id', '?')}: {error}", file=sys.stderr)
    # 成果物が無い作品は作品一覧から外し、失敗記録だけに残す（再試行で一覧へ戻った作品の重複を防ぐ）
    failed_ids = set(data.get("failed", {}))
    data["works"] = [
        w for w in data["works"]
        if not (w.get("id") in failed_ids and not (DATA_DIR / w["output"]["midi"]).exists())
    ]
    # 生成日を含めて manifest を保存する
    save_manifest_data(data)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
