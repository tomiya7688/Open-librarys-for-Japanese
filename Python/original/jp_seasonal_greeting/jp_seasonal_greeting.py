"""月ごとの時候の挨拶（「新緑の候」など）を返す（標準ライブラリのみ）。

月（1〜12 の int）を受け取り、対応する時候の挨拶の文字列を返す。
"""

# 月（1〜12）から時候の挨拶への対応表。添字は月から 1 を引いた位置
_GREETINGS = (
    "新春の候",
    "晩冬の候",
    "早春の候",
    "陽春の候",
    "新緑の候",
    "梅雨の候",
    "盛夏の候",
    "残暑の候",
    "初秋の候",
    "秋冷の候",
    "晩秋の候",
    "寒冷の候",
)


# {
#   "責務": {"_require_month": "月が bool でない int で、1 から 12 の範囲にあることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "1 から 12 の範囲外なら ValueError を送出する"],
#   "引数": {"month": "確かめる月"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1 から 12 の範囲外"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_month(month) -> None:
    # bool は int の一種だが、月としては受け付けない
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError("month は整数（int）である必要があります")
    # 月は 1 月から 12 月の範囲に限る
    if month < 1 or month > 12:
        raise ValueError("month は 1 以上 12 以下である必要があります")


# {
#   "責務": {"seasonal_greeting": "月に対応する時候の挨拶を返す"},
#   "処理": ["month を検査する", "対応表から月に対応する挨拶を取り出す"],
#   "引数": {"month": "挨拶を選ぶ月（1〜12 の int）"},
#   "戻り値": {"greeting": "時候の挨拶（例: 新緑の候）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1 から 12 の範囲外"},
#   "補足": ["戻り値は「の候」を含む形の文字列", "同じ月には常に同じ文字列を返す"]
# }
def seasonal_greeting(month: int) -> str:
    # 不正な月は先に弾く
    _require_month(month)
    # 月は 1 始まりなので、添字は月から 1 を引いて求める
    return _GREETINGS[month - 1]
