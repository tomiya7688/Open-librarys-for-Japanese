"""整数を日本語の読み（ひらがな）にする（標準ライブラリのみ）。

0 以上 10^12 未満の int を扱う。上の桁から 4 桁ずつ区切り、兆・億・万の単位を付けて読む。
各区切り（0〜9999）の中は「千・百・十・一」の順に読む。
"""

# 扱う整数の上限（この値未満だけを受け付ける）
_LIMIT = 10**12

# 数全体が 0 のときの読み
_ZERO = "ぜろ"

# 1 の位の数字の読み（1〜9）。1 の位の 1 は「いち」と読む
_DIGITS = {
    1: "いち",
    2: "に",
    3: "さん",
    4: "よん",
    5: "ご",
    6: "ろく",
    7: "なな",
    8: "はち",
    9: "きゅう",
}

# 千の位の読み（1〜9）。1 は「いち」を省いて「せん」と読む。3 と 8 は促音になる
_THOUSANDS = {
    1: "せん",
    2: "にせん",
    3: "さんぜん",
    4: "よんせん",
    5: "ごせん",
    6: "ろくせん",
    7: "ななせん",
    8: "はっせん",
    9: "きゅうせん",
}

# 百の位の読み（1〜9）。1 は「いち」を省いて「ひゃく」と読む。3・6・8 は促音になる
_HUNDREDS = {
    1: "ひゃく",
    2: "にひゃく",
    3: "さんびゃく",
    4: "よんひゃく",
    5: "ごひゃく",
    6: "ろっぴゃく",
    7: "ななひゃく",
    8: "はっぴゃく",
    9: "きゅうひゃく",
}

# 十の位の読み（1〜9）。1 は「いち」を省いて「じゅう」と読む（10 は「じゅう」）
_TENS = {
    1: "じゅう",
    2: "にじゅう",
    3: "さんじゅう",
    4: "よんじゅう",
    5: "ごじゅう",
    6: "ろくじゅう",
    7: "ななじゅう",
    8: "はちじゅう",
    9: "きゅうじゅう",
}

# 単位（区切りの大きさと単位名）。上の位から順に並べる
_UNITS = (
    (10**12, "ちょう"),
    (10**8, "おく"),
    (10**4, "まん"),
)

# 値が 1 のときに「いち」と単位を続けず、まとめて読む単位（兆の 1 は「いっちょう」）
# 注意: 10^12 未満の入力では兆の区切りは 0 になるため、この分岐は実際には使われない
_SPECIAL_ONE_UNITS = {
    10**12: "いっちょう",
}


# {
#   "責務": {"_require_int": "引数が bool でない int であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する"],
#   "引数": {"number": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない"},
#   "補足": ["reading_of の先頭で呼び、型の誤りを早く知らせる"]
# }
def _require_int(number) -> None:
    # bool は int の一種だが、数としては受け付けない
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number は整数（int）である必要があります")


# {
#   "責務": {"_read_chunk": "1〜9999 の区切りを「千・百・十・一」の順に読みにする"},
#   "処理": ["千・百・十・一の各桁を取り出す", "0 でない桁だけを対応表で読みにして連結する"],
#   "引数": {"value": "読む区切りの値（1〜9999）"},
#   "戻り値": {"text": "区切りの読み（ひらがな）"},
#   "補足": ["0 の桁は読まない", "単位（まん・おく・ちょう）は付けない"]
# }
def _read_chunk(value: int) -> str:
    # 千の位・百の位・十の位・一の位を取り出す
    thousands = value // 1000
    hundreds = value // 100 % 10
    tens = value // 10 % 10
    ones = value % 10

    text = ""
    # 0 の桁は読まない
    if thousands:
        text += _THOUSANDS[thousands]
    if hundreds:
        text += _HUNDREDS[hundreds]
    if tens:
        text += _TENS[tens]
    if ones:
        text += _DIGITS[ones]
    return text


# {
#   "責務": {"reading_of": "0 以上 10^12 未満の整数を日本語の読み（ひらがな）にする"},
#   "処理": [
#     "number が bool でない int か確かめる",
#     "0 以上 10^12 未満か確かめる",
#     "0 なら「ぜろ」を返す",
#     "兆・億・万の区切りを上の位から順に読み、0 の区切りは読まない",
#     "1 の位の区切り（0〜9999）を読む",
#     "読みを連結して返す"
#   ],
#   "引数": {"number": "読みにする整数（0 以上 10^12 未満）"},
#   "戻り値": {"reading": "整数の読み（ひらがな）"},
#   "エラー": {
#     "TypeError": "bool または int でない",
#     "ValueError": "0 未満、または 10^12 以上"
#   },
#   "補足": [
#     "英語名が正。日本語の別名は 日本語.py の 読み",
#     "万・億の単位で値が 1 のときも「いち」を付ける（1 万は「いちまん」）"
#   ]
# }
def reading_of(number: int) -> str:
    # 型を確かめる（bool と int 以外は TypeError）
    _require_int(number)
    # 範囲を確かめる（0 以上 10^12 未満だけ受け付ける）
    if number < 0 or number >= _LIMIT:
        raise ValueError("number は 0 以上 10^12 未満である必要があります")
    if number == 0:
        return _ZERO

    parts = []
    # 兆・億・万の区切りを上の位から読む
    for unit_value, unit_name in _UNITS:
        # この単位の区切りの値（0〜9999）
        chunk = number // unit_value % 10000
        # 区切りの値が 0 の単位は読まない
        if chunk == 0:
            continue
        if chunk == 1 and unit_value in _SPECIAL_ONE_UNITS:
            # 兆の 1 は「いっちょう」と読む
            parts.append(_SPECIAL_ONE_UNITS[unit_value])
        else:
            parts.append(_read_chunk(chunk) + unit_name)

    # 1 の位の区切り（0〜9999）を読む
    rest = number % 10000
    if rest:
        parts.append(_read_chunk(rest))

    return "".join(parts)
