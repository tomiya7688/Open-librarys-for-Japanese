"""日本語の CSV の文字コード（UTF-8・UTF-8 BOM 付き・CP932）を判定し、読み込む関数（標準ライブラリのみ）。

判定は先頭 1 MiB だけを見るヒューリスティックです。
"""

import codecs
import csv
import os
from typing import List

# 判定と読み込みで先頭から見るバイト数（1 MiB）
_SAMPLE_BYTES = 1048576

# UTF-8 の BOM（EF BB BF）
_UTF8_BOM = b"\xef\xbb\xbf"


# {
#   "責務": {"_check_path": "パスが str か os.PathLike かを確かめ、文字列のパスにする"},
#   "処理": ["path が str または os.PathLike か判定する", "os.fspath で文字列のパスにする", "結果が str でなければ TypeError を送出する"],
#   "引数": {"path": "確かめるパス"},
#   "戻り値": {"resolved": "文字列のパス"},
#   "エラー": {"TypeError": "path が str でも os.PathLike でもない、または文字列のパスにならない"},
#   "補足": ["bytes のパスは受け付けない"]
# }
def _check_path(path) -> str:
    # 対象外の型は、ファイルを開く前に止める
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path は str または os.PathLike である必要があります")
    # os.PathLike は文字列のパスにする
    resolved = os.fspath(path)
    if not isinstance(resolved, str):
        raise TypeError("path は文字列のパスである必要があります")
    return resolved


# {
#   "責務": {"_can_decode": "バイト列が指定した文字コードで復号できるかを確かめる"},
#   "処理": ["増分デコーダを作る", "truncated が真なら末尾の未完成な並びを残して復号する", "エラーが出なければ True を返す"],
#   "引数": {
#     "data": "確かめるバイト列",
#     "encoding": "文字コードの名前（utf-8・cp932 など）",
#     "truncated": "data が元のデータの途中で切られている場合は True"
#   },
#   "戻り値": {"result": "復号できれば True、できなければ False"},
#   "補足": ["truncated が True のとき、末尾の不完全な 1 文字は未完成として扱い、エラーにしない"]
# }
def _can_decode(data: bytes, encoding: str, truncated: bool) -> bool:
    # final=False にすると、末尾の不完全な並びはエラーにせず次の入力を待つ扱いになる
    decoder = codecs.getincrementaldecoder(encoding)()
    try:
        decoder.decode(data, final=not truncated)
    except UnicodeDecodeError:
        return False
    return True


# {
#   "責務": {"detect_encoding": "バイト列の文字コードの名前を判定する"},
#   "処理": [
#     "data が bytes か判定する",
#     "先頭が UTF-8 の BOM なら utf-8-sig を返す",
#     "先頭 1 MiB を取り出す",
#     "UTF-8 として復号できれば utf-8 を返す",
#     "CP932 として復号できれば cp932 を返す",
#     "どちらでもなければ ValueError を送出する"
#   ],
#   "引数": {"data": "判定するバイト列（先頭 1 MiB だけを見る）"},
#   "戻り値": {"encoding": "\"utf-8-sig\"・\"utf-8\"・\"cp932\" のいずれか"},
#   "エラー": {
#     "TypeError": "data が bytes ではない",
#     "ValueError": "UTF-8 にも CP932 にも復号できない"
#   },
#   "補足": [
#     "BOM があれば本文の復号は確かめない（後で読むときに UnicodeDecodeError になる場合がある）",
#     "1 MiB 以上のデータでは、先頭の 1 MiB の末尾で切れた UTF-8 の文字を許容する",
#     "判定はヒューリスティックで、必ず正しい文字コードを当てるものではない"
#   ]
# }
def detect_encoding(data: bytes) -> str:
    # bytes 以外は判定の対象にできないため、ここで止める
    if not isinstance(data, bytes):
        raise TypeError("data は bytes である必要があります")

    # UTF-8 の BOM があれば、BOM を読み飛ばす utf-8-sig とする
    if data.startswith(_UTF8_BOM):
        return "utf-8-sig"

    # 判定に使うのは先頭 1 MiB だけ
    sample = data[:_SAMPLE_BYTES]
    # 1 MiB 以上あったときは、先頭の切れ目が文字の途中かもしれない
    truncated = len(data) >= _SAMPLE_BYTES

    if _can_decode(sample, "utf-8", truncated):
        return "utf-8"
    if _can_decode(sample, "cp932", truncated):
        return "cp932"

    raise ValueError("文字コードを判定できません（UTF-8 にも CP932 にも復号できません）")


# {
#   "責務": {"_detect_file_encoding": "ファイル先頭 1 MiB を読み、文字コードを判定する"},
#   "処理": ["ファイルを バイナリで開き、先頭 1 MiB を読む", "読んだバイト列を detect_encoding に渡す"],
#   "引数": {"path": "文字列のパス"},
#   "戻り値": {"encoding": "判定した文字コードの名前"},
#   "エラー": {
#     "FileNotFoundError": "ファイルが存在しない",
#     "ValueError": "文字コードを判定できない"
#   },
#   "補足": ["ファイルが 1 MiB より小さい場合は、ファイル全体を判定に使う"]
# }
def _detect_file_encoding(path: str) -> str:
    # 判定に使う先頭だけを読む（ファイル全体は読まない）
    with open(path, "rb") as f:
        head = f.read(_SAMPLE_BYTES)
    return detect_encoding(head)


# {
#   "責務": {"read_csv_text": "CSV ファイルを判定した文字コードで読み、文字列にする"},
#   "処理": [
#     "path が str か os.PathLike か確かめる",
#     "先頭 1 MiB から文字コードを判定する",
#     "判定した文字コードでファイル全体を読む（改行は変換しない）"
#   ],
#   "引数": {"path": "読み込む CSV ファイルのパス（str または os.PathLike）"},
#   "戻り値": {"text": "ファイル全体の文字列（UTF-8 BOM 付きの場合、BOM は含まない）"},
#   "副作用": {"ファイル": "読み取りのみ。書き込みはしない"},
#   "エラー": {
#     "TypeError": "path が str でも os.PathLike でもない",
#     "FileNotFoundError": "ファイルが存在しない",
#     "ValueError": "文字コードを判定できない、または判定した文字コードで読めない（UnicodeDecodeError を含む）"
#   },
#   "補足": ["ファイルは 2 回開く（判定用に先頭 1 MiB、本読み込み用に全体）"]
# }
def read_csv_text(path) -> str:
    # 対象外の型やパスはここで確かめる
    resolved = _check_path(path)
    # 先頭 1 MiB から文字コードを決める
    encoding = _detect_file_encoding(resolved)
    # newline="" で改行をそのまま残し、csv モジュールに任せられるようにする
    with open(resolved, "r", encoding=encoding, newline="") as f:
        return f.read()


# {
#   "責務": {"read_csv_rows": "CSV ファイルを判定した文字コードで読み、行のリストを返す"},
#   "処理": [
#     "path が str か os.PathLike か確かめる",
#     "先頭 1 MiB から文字コードを判定する",
#     "判定した文字コードでファイルを開く（newline=\"\"）",
#     "csv.reader で行ごとに分け、リストにまとめる"
#   ],
#   "引数": {"path": "読み込む CSV ファイルのパス（str または os.PathLike）"},
#   "戻り値": {"rows": "行（文字列のリスト）のリスト。改行の扱いは csv の既定に従う"},
#   "副作用": {"ファイル": "読み取りのみ。書き込みはしない"},
#   "エラー": {
#     "TypeError": "path が str でも os.PathLike でもない",
#     "FileNotFoundError": "ファイルが存在しない",
#     "ValueError": "文字コードを判定できない、または判定した文字コードで読めない（UnicodeDecodeError を含む）"
#   },
#   "補足": ["引用符の中の改行は、1 つのフィールドとして扱う（csv モジュールの既定）"]
# }
def read_csv_rows(path) -> List[List[str]]:
    # 対象外の型やパスはここで確かめる
    resolved = _check_path(path)
    # 先頭 1 MiB から文字コードを決める
    encoding = _detect_file_encoding(resolved)
    # newline="" にして、csv.reader が改行を正しく扱えるようにする
    with open(resolved, "r", encoding=encoding, newline="") as f:
        return list(csv.reader(f))
