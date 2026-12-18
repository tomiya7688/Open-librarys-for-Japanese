"""日本語の全角・半角とかな・カナの表記を揃える関数群（標準ライブラリのみ）。"""

import re
import unicodedata

# 全角英数記号（U+FF01〜U+FF5E）と半角（U+0021〜U+007E）の差
_FULLWIDTH_OFFSET = 0xFEE0

# 全角から半角へ変換する str.translate 用の表
_TO_HALFWIDTH_TABLE = {code: code - _FULLWIDTH_OFFSET for code in range(0xFF01, 0xFF5F)}

# 半角から全角へ変換する str.translate 用の表
_TO_FULLWIDTH_TABLE = {code: code + _FULLWIDTH_OFFSET for code in range(0x21, 0x7F)}

# ひらがなとカタカナの差（U+3041〜U+3096 と U+30A1〜U+30F6 の対応）
_KANA_OFFSET = 0x60

# ひらがなをカタカナにする str.translate 用の表
_TO_KATAKANA_TABLE = {code: code + _KANA_OFFSET for code in range(0x3041, 0x3097)}

# カタカナをひらがなにする str.translate 用の表
_TO_HIRAGANA_TABLE = {code: code - _KANA_OFFSET for code in range(0x30A1, 0x30F7)}

# NFKC で揃えてよいかなと半角カナの連続区間（句読点・中点・長音以外の記号は含めない）
_KANA_RUN = re.compile(
    "[\u3041-\u3096\u3099\u309A\u309D\u309E\u30A1-\u30FA\u30FC-\u30FE\uFF66-\uFF9F]+"
)


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は変換の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_normalize_kana_runs": "かなと半角カナの連続区間を NFKC で揃える（半角カナの全角化と濁点・半濁点の結合）"},
#   "処理": ["対象区間を正規表現で探す", "各区間を NFKC で正規化する", "区間の外の文字はそのまま残す"],
#   "引数": {"text": "揃える文字列"},
#   "戻り値": {"result": "かなと半角カナの区間を NFKC で揃えた文字列"},
#   "補足": ["漢字・句読点・中点・長音記号は区間に含まれないため変わらない"]
# }
def _normalize_kana_runs(text: str) -> str:
    # 区間ごとに NFKC を掛け、半角カナの濁点は直前の文字と結合させる
    return _KANA_RUN.sub(lambda match: unicodedata.normalize("NFKC", match.group(0)), text)


# {
#   "責務": {"to_halfwidth_ascii": "全角の英数字と記号を半角にする"},
#   "処理": ["text が str か確かめる", "U+FF01〜U+FF5E を 0xFEE0 だけ減らして半角にする", "それ以外の文字はそのまま残す"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "全角の英数字と記号を半角にした文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["漢字・かな・カナ・半角カナ・全角スペース（U+3000）は変換しない"]
# }
def to_halfwidth_ascii(text: str) -> str:
    # 型を確かめてから変換表で置き換える
    _require_str(text)
    return text.translate(_TO_HALFWIDTH_TABLE)


# {
#   "責務": {"to_fullwidth_ascii": "半角の英数字と記号を全角にする"},
#   "処理": ["text が str か確かめる", "U+0021〜U+007E に 0xFEE0 を足して全角にする", "それ以外の文字はそのまま残す"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "半角の英数字と記号を全角にした文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["半角カナは全角にしない（全角にするのは to_katakana などの役割）", "半角スペースは対象外"]
# }
def to_fullwidth_ascii(text: str) -> str:
    # 型を確かめてから変換表で置き換える
    _require_str(text)
    return text.translate(_TO_FULLWIDTH_TABLE)


# {
#   "責務": {"to_katakana": "ひらがなをカタカナにする（半角カナは全角にしてから揃える）"},
#   "処理": ["text が str か確かめる", "かなと半角カナの区間を NFKC で揃える", "U+3041〜U+3096 を 0x60 だけ足してカタカナにする"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "ひらがなをカタカナにした文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["漢字・長音記号「ー」・中点などの記号は変換しない", "濁点・半濁点は NFKC で 1 文字に結合する"]
# }
def to_katakana(text: str) -> str:
    # 型を確かめ、半角カナと濁点を全角の 1 文字にそろえてから移す
    _require_str(text)
    composed = _normalize_kana_runs(text)
    return composed.translate(_TO_KATAKANA_TABLE)


# {
#   "責務": {"to_hiragana": "カタカナをひらがなにする（半角カナは全角にしてから揃える）"},
#   "処理": ["text が str か確かめる", "かなと半角カナの区間を NFKC で揃える", "U+30A1〜U+30F6 から 0x60 を引いてひらがなにする"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "カタカナをひらがなにした文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["漢字・長音記号「ー」・中点などの記号は変換しない", "濁点・半濁点は NFKC で 1 文字に結合する"]
# }
def to_hiragana(text: str) -> str:
    # 型を確かめ、半角カナと濁点を全角の 1 文字にそろえてから移す
    _require_str(text)
    composed = _normalize_kana_runs(text)
    return composed.translate(_TO_HIRAGANA_TABLE)


# {
#   "責務": {"normalize_japanese": "英数字を半角にし、かなをカタカナに揃えて日本語の表記を一度で正規化する"},
#   "処理": ["text が str か確かめる", "to_halfwidth_ascii で英数字と記号を半角にする", "to_katakana でかなとカナをカタカナに揃える"],
#   "引数": {"text": "正規化する文字列"},
#   "戻り値": {"result": "英数字が半角、かなとカナがカタカナに揃った文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["漢字・長音記号・中点などは変換しない", "検索や照合の前処理に使う想定"]
# }
def normalize_japanese(text: str) -> str:
    # 英数字を先に半角にし、次にかなをカタカナへ揃える
    _require_str(text)
    return to_katakana(to_halfwidth_ascii(text))
