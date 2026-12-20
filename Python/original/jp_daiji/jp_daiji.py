"""大字（壱・弐・参 など）の金額表記を作る（標準ライブラリのみ）。

0 以上 10^12 未満の整数を扱う。「円」は付けない。
4 桁ずつ区切り、区切りの中は阡・佰・拾の単位で書く。どの桁の 1 も「壱」と書く。
"""

# 数字の大字（0 は「零」。1 は「壱」と書く。0 の桁は書かない）
_DIGITS = ("零", "壱", "弐", "参", "肆", "伍", "陸", "漆", "捌", "玖")

# 区切り（4 桁）の中の位の単位（添字は位。0 は一の位で単位を書かない）
_SECTION_UNITS = ("", "拾", "佰", "阡")

# 区切りの単位（添字は区切りの番号。0 は一の区切りで単位を書かない）
_GROUP_UNITS = ("", "萬", "億", "兆")

# 扱う金額の上限（この値より小さい整数だけを受け付ける）
_LIMIT = 10 ** 12


# {
#   "責務": {"_require_amount": "金額が 0 以上 10^12 未満の整数（bool を除く）であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "範囲外なら ValueError を送出する"],
#   "引数": {"number": "確かめる金額（円を付けない整数）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "0 未満、または 10^12 以上"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_amount(number) -> None:
    # bool は int の一種だが、金額としては受け付けない
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number は整数（int）である必要があります")
    # 0 以上 10^12 未満だけ受け付ける
    if number < 0 or number >= _LIMIT:
        raise ValueError("number は 0 以上 10^12 未満である必要があります")


# {
#   "責務": {"_section_to_daiji": "4 桁以下の区切りの値を、阡・佰・拾の単位付きの大字にする"},
#   "処理": ["千の位から一の位へ順に桁を取り出す", "0 の桁は書かず、0 以外の桁だけ数字と単位を書く", "1 は「壱」と書く"],
#   "引数": {"section": "0 以上 9999 以下の区切りの値"},
#   "戻り値": {"result": "区切りを表す大字の文字列（値が 0 なら空文字）"},
#   "補足": ["区切りの単位（萬・億・兆）は付けない。呼び出し元で付ける"]
# }
def _section_to_daiji(section: int) -> str:
    text = ""
    # 千・百・十・一の位を上の位から順に見る（位 3 が千、位 0 が一）
    for position in range(3, -1, -1):
        digit = section // (10 ** position) % 10
        # 0 の桁は書かない
        if digit == 0:
            continue
        # 数字の大字を書く（1 は「壱」）
        text += _DIGITS[digit]
        # 一の位（位 0）は単位を書かない
        text += _SECTION_UNITS[position]
    return text


# {
#   "責務": {"to_daiji_amount": "0 以上 10^12 未満の整数を大字の金額表記にする（「円」は付けない）"},
#   "処理": ["number を検査する", "0 なら「零」を返す", "4 桁ずつ下の位から区切る", "区切りの値が 0 なら単位を書かない", "0 でない区切りは大字と萬・億の単位を付ける", "上の位から順に連結して返す"],
#   "引数": {"number": "大字にする整数（0 以上 10^12 未満）"},
#   "戻り値": {"result": "大字の金額の文字列（例: 1234 は「壱阡弐佰参拾肆」）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "0 未満、または 10^12 以上"},
#   "補足": ["入力は int のみ。小数や文字列は受け付けない", "10^12 未満のため兆の単位は実際には付かない"]
# }
def to_daiji_amount(number):
    # 入力を検査する（不正なら TypeError または ValueError）
    _require_amount(number)
    # 0 は「零」と書く
    if number == 0:
        return _DIGITS[0]
    # 区切りを下の位から順に作る
    parts = []
    rest = number
    group_index = 0
    while rest > 0:
        # 下の 4 桁を取り出す
        section = rest % 10000
        rest //= 10000
        # 区切りの値が 0 なら単位を書かない
        if section != 0:
            parts.append(_section_to_daiji(section) + _GROUP_UNITS[group_index])
        group_index += 1
    # 上の位から順に連結する（parts は下の位から入っているので逆順にする）
    return "".join(reversed(parts))
