"""氏名への敬称付与と、姓名の順の入れ替え（標準ライブラリの re のみ）。

敬称は 様・さん・先生・殿・君 のみを受け付ける。
姓名の入れ替えは、半角または全角の空白 1 つで区切られた 2 語だけを扱う。
"""

import re

# 受け付ける敬称の一覧（これ以外は ValueError）
_HONORIFICS = ("様", "さん", "先生", "殿", "君")

# 既定の敬称
_DEFAULT_HONORIFIC = "様"

# 半角または全角（U+3000）の空白 1 つで区切られた 2 語の形（語は空白を含まない 1 文字以上）
_TWO_WORDS_PATTERN = re.compile(r"(\S+)([ \u3000])(\S+)")


# {
#   "責務": {"_require_text": "値が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {
#     "value": "確かめる値",
#     "label": "エラーメッセージに出す引数の名前"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない値"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_text(value, label: str) -> None:
    # str 以外（bytes や数値など）は受け付けない
    if not isinstance(value, str):
        raise TypeError(f"{label} は str である必要があります")


# {
#   "責務": {"add_honorific": "氏名に敬称を付けて返す。同じ敬称で既に終わる場合は重ねずにそのまま返す"},
#   "処理": [
#     "name と honorific が str であることを確かめる",
#     "honorific が受け付ける敬称の一覧にあることを確かめる",
#     "name が空白だけ、または空なら ValueError を送出する",
#     "name が同じ敬称で終わるなら name をそのまま返す",
#     "name の末尾に honorific を付けて返す"
#   ],
#   "引数": {
#     "name": "敬称を付ける氏名（str）",
#     "honorific": "付ける敬称（様・さん・先生・殿・君のいずれか。既定は「様」）"
#   },
#   "戻り値": {"result": "敬称を付けた氏名（str）"},
#   "エラー": {
#     "TypeError": "name または honorific が str でない",
#     "ValueError": "敬称が一覧にない、または氏名が空白だけ・空"
#   },
#   "補足": [
#     "末尾の空白は削らず、そのまま扱う",
#     "「先生」「殿」など、既に同じ敬称で終わる名前は二重に付けない"
#   ]
# }
def add_honorific(name, honorific=_DEFAULT_HONORIFIC):
    # 引数の型を確かめる
    _require_text(name, "name")
    _require_text(honorific, "honorific")
    # 敬称が受け付ける一覧にあるかを確かめる
    if honorific not in _HONORIFICS:
        raise ValueError("honorific は 様・さん・先生・殿・君のいずれかである必要があります")
    # 空白だけの氏名は受け付けない
    if name.strip() == "":
        raise ValueError("name は空でない必要があります")
    # 既に同じ敬称で終わるなら、重ねずにそのまま返す
    if name.endswith(honorific):
        return name
    # 氏名の末尾に敬称を付けて返す
    return name + honorific


# {
#   "責務": {"reverse_name_order": "半角または全角の空白で区切られた 2 語の姓名を入れ替えて返す"},
#   "処理": [
#     "text が str であることを確かめる",
#     "text が半角または全角の空白 1 つで区切られた 2 語かを正規表現で確かめる",
#     "2 語を後ろの語・区切り・前の語の順に並べ直して返す"
#   ],
#   "引数": {"text": "入れ替える姓名（例: 「山田 太郎」）"},
#   "戻り値": {"result": "姓と名の順を入れ替えた文字列（例: 「太郎 山田」）"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "区切りがない、または 3 語以上、または空白だけ・空"
#   },
#   "補足": [
#     "区切りの空白は元の文字（半角か全角）をそのまま使う",
#     "連続した空白や前後の空白は 2 語の形にならないため ValueError になる"
#   ]
# }
def reverse_name_order(text):
    # 引数の型を確かめる
    _require_text(text, "text")
    # 半角または全角の空白 1 つで区切られた 2 語の形かを確かめる
    match = _TWO_WORDS_PATTERN.fullmatch(text)
    if match is None:
        raise ValueError("text は半角または全角の空白 1 つで区切られた 2 語である必要があります")
    # 前の語・区切り・後の語を取り出す
    first, separator, second = match.group(1), match.group(2), match.group(3)
    # 後ろの語を先に、前の語を後に並べて返す
    return second + separator + first
