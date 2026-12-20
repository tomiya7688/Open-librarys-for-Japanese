"""日本の住所の番地表記を統一する（標準ライブラリの re のみ）。

全角の数字（０〜９）を半角にし、ハイフン類を半角の - に統一する。
丁目・番地・番・号の語はそのまま残す。住所の実在は確かめない。
"""

import re

# 半角の - に統一するハイフン類（全角の－、長音の ー、マイナス記号の − など）
_HYPHEN_CHARS = "\uFF0D\u30FC\u2212\u2015\u2010\u2011\u2012\u2013\u2014\u2043\uFE63"

# 全角の数字（０〜９）を半角の数字に、ハイフン類を半角の - に置き換える対応表
_TRANSLATION = {}
for _index, _full in enumerate("０１２３４５６７８９"):
    _TRANSLATION[ord(_full)] = str(_index)
for _hyphen in _HYPHEN_CHARS:
    _TRANSLATION[ord(_hyphen)] = "-"

# 漢字で書いた末尾の番地部分（例: 1丁目2番3号、2番地、3番6号）
# 丁目と号は省略できる。番地は「番」か「番地」で終わる数字として読む
_KANJI_BLOCK = re.compile(r"(?:([0-9]+)丁目)?([0-9]+)番(?:地)?(?:([0-9]+)号)?\Z")

# 半角の - で区切った末尾の番地部分（丁目-番地-号の順。例: 1-2-3）
_HYPHEN_BLOCK = re.compile(r"([0-9]+)-([0-9]+)-([0-9]+)\Z")


# {
#   "責務": {"_require_str": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない値が渡された"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_str(text) -> None:
    # str 以外（bytes や None を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")


# {
#   "責務": {"normalize_address": "住所の番地表記を統一する（全角の数字を半角、ハイフン類を -）"},
#   "処理": ["text が str か検査する", "全角の数字を半角の数字に置き換える", "ハイフン類を半角の - に置き換える", "丁目・番地・番・号の語はそのまま残す"],
#   "引数": {"text": "正規化する住所の文字列"},
#   "戻り値": {"result": "表記を統一した文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["住所の実在は確かめない", "空白や漢字は変えない", "カタカナの長音「ー」もハイフンとして - に置き換える"]
# }
def normalize_address(text: str) -> str:
    # 入力が文字列かを先に確かめる
    _require_str(text)
    # 対応表に従って一文字ずつ置き換える
    return text.translate(_TRANSLATION)


# {
#   "責務": {"split_block_number": "住所の末尾の番地部分を丁目・番地・号に分ける"},
#   "処理": ["text が str か検査する", "normalize_address で全角数字とハイフン類を統一する", "漢字形（1丁目2番3号）の末尾を探す", "見つからなければハイフン形（1-2-3）の末尾を探す", "どちらも無ければ ValueError を送出する"],
#   "引数": {"text": "番地部分を末尾に含む住所の文字列（全角・半角のどちらでもよい）"},
#   "戻り値": {"result": "(丁目, 番地, 号) のタプル。丁目・号が無い場合は None"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "末尾に番地（番）が読み取れない（数字が無い場合を含む）"
#   },
#   "補足": ["返す値は数字の文字列（例: \"1\"）か None", "ハイフン形は 丁目-番地-号 の順と解釈する", "例: 「1丁目2番3号」は 1・2・3 に分かれる"]
# }
def split_block_number(text: str) -> tuple:
    # 入力が文字列かを先に確かめる
    _require_str(text)
    # 全角の数字とハイフン類を統一してから分ける
    normalized = normalize_address(text)

    # 漢字で書いた番地部分を末尾から探す
    match = _KANJI_BLOCK.search(normalized)
    if match is not None:
        # 丁目と号は無い場合 None になる
        return (match.group(1), match.group(2), match.group(3))

    # 半角ハイフンで区切った番地部分を探す
    match = _HYPHEN_BLOCK.search(normalized)
    if match is not None:
        return (match.group(1), match.group(2), match.group(3))

    # どちらの形も無ければ番地が読み取れない
    raise ValueError("末尾に番地（番）が読み取れません")
