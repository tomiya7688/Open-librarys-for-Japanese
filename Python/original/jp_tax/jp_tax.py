"""消費税の税込・税抜の計算と端数処理（標準ライブラリの decimal のみ）。

金額は 0 以上の整数の円、税率は 0 以上 100 以下の整数の百分率で扱う。
計算は decimal.Decimal で行い、結果は端数処理の規則で整数の円にする。
"""

import decimal
from decimal import Decimal

# 端数処理の名前から decimal の丸めモードへの対応表（四捨五入は 0.5 円を切り上げる ROUND_HALF_UP）
_ROUNDING_MODES = {
    "floor": decimal.ROUND_FLOOR,
    "round": decimal.ROUND_HALF_UP,
    "ceil": decimal.ROUND_CEILING,
}

# 割り算の途中の精度（桁数）。端数処理の前に丸め誤差が入らないよう大きめにする
_PRECISION = 60


# {
#   "責務": {"_require_price": "金額が 0 以上の整数（bool を除く）であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "負なら ValueError を送出する"],
#   "引数": {"price": "確かめる金額（円）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "負の値"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_price(price) -> None:
    # bool は int の一種だが、金額としては受け付けない
    if isinstance(price, bool) or not isinstance(price, int):
        raise TypeError("price は整数（int）である必要があります")
    # 金額は負にならない
    if price < 0:
        raise ValueError("price は 0 以上である必要があります")


# {
#   "責務": {"_require_rate": "税率が 0 以上 100 以下の整数（bool を除く）であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "範囲外なら ValueError を送出する"],
#   "引数": {"rate": "確かめる税率（百分率の整数）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "0 から 100 の範囲外"},
#   "補足": ["小数の税率（8.5 など）は TypeError になる"]
# }
def _require_rate(rate) -> None:
    # bool は int の一種だが、税率としては受け付けない
    if isinstance(rate, bool) or not isinstance(rate, int):
        raise TypeError("rate は整数（int）である必要があります")
    # 税率は 0% から 100% の範囲に限る
    if rate < 0 or rate > 100:
        raise ValueError("rate は 0 以上 100 以下である必要があります")


# {
#   "責務": {"_require_rounding": "端数処理の名前が floor・round・ceil のいずれかであることを確かめる"},
#   "処理": ["文字列でなければ ValueError を送出する", "対応表にない名前なら ValueError を送出する"],
#   "引数": {"rounding": "確かめる端数処理の名前"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"ValueError": "文字列でない、または対応表にない名前"},
#   "補足": ["不明な名前は黙って既定値にせず、必ずエラーにする"]
# }
def _require_rounding(rounding) -> None:
    # 文字列で、かつ対応表にある名前だけ受け付ける
    if not isinstance(rounding, str) or rounding not in _ROUNDING_MODES:
        raise ValueError("rounding は floor・round・ceil のいずれかである必要があります")


# {
#   "責務": {"_divide_and_round": "整数の分子÷分母を Decimal で求め、指定の端数処理で整数の円にする"},
#   "処理": ["Decimal の精度を上げた文脈で分子÷分母を計算する", "端数処理の名前から丸めモードを選ぶ", "小数点以下を丸めて整数にする"],
#   "引数": {
#     "numerator": "割られる整数（分子）",
#     "denominator": "割る整数（分母、正の値）",
#     "rounding": "端数処理の名前（floor・round・ceil）"
#   },
#   "戻り値": {"result": "端数処理を済ませた整数の円"},
#   "補足": ["呼び出し元で引数を検査済みであることを前提とする"]
# }
def _divide_and_round(numerator: int, denominator: int, rounding: str) -> int:
    # 割り算の途中で精度が落ちないよう、文脈の精度を一時的に上げる
    with decimal.localcontext() as context:
        context.prec = _PRECISION
        # 整数同士の割り算を Decimal で行う（誤差を避けるため float は使わない）
        quotient = Decimal(numerator) / Decimal(denominator)
        # 1 円未満を指定の丸めモードで捨て、整数にする
        rounded = quotient.quantize(Decimal(1), rounding=_ROUNDING_MODES[rounding])
    return int(rounded)


# {
#   "責務": {"tax_amount": "税抜額に対する消費税額（円）を求める"},
#   "処理": ["price・rate・rounding を検査する", "price × rate を 100 で割り、端数処理する"],
#   "引数": {
#     "price": "税抜額（0 以上の整数の円）",
#     "rate": "税率の百分率（0 以上 100 以下の整数。省略時は 10）",
#     "rounding": "端数処理（floor・round・ceil。省略時は floor）"
#   },
#   "戻り値": {"result": "消費税額（整数の円）"},
#   "エラー": {
#     "TypeError": "price または rate が整数でない（bool・小数を含む）",
#     "ValueError": "price が負、rate が範囲外、rounding が不明な名前"
#   },
#   "補足": ["例: tax_amount(99) は 99 × 10 ÷ 100 = 9.9 を切り捨てて 9 になる"]
# }
def tax_amount(price, rate=10, rounding="floor") -> int:
    # 入力をすべて検査してから計算する
    _require_price(price)
    _require_rate(rate)
    _require_rounding(rounding)
    # 税抜額 × 税率 ÷ 100 を端数処理して消費税額にする
    return _divide_and_round(price * rate, 100, rounding)


# {
#   "責務": {"with_tax": "税抜額から税込額（円）を求める"},
#   "処理": ["消費税額を tax_amount で求める", "税抜額と消費税額を足す"],
#   "引数": {
#     "price": "税抜額（0 以上の整数の円）",
#     "rate": "税率の百分率（0 以上 100 以下の整数。省略時は 10）",
#     "rounding": "端数処理（floor・round・ceil。省略時は floor）"
#   },
#   "戻り値": {"result": "税込額（整数の円）"},
#   "エラー": {
#     "TypeError": "price または rate が整数でない（bool・小数を含む）",
#     "ValueError": "price が負、rate が範囲外、rounding が不明な名前"
#   },
#   "補足": ["税込額 = 税抜額 + tax_amount(税抜額)。例: with_tax(99) は 99 + 9 = 108"]
# }
def with_tax(price, rate=10, rounding="floor") -> int:
    # 消費税額は端数処理済みの整数なので、そのまま足す
    return price + tax_amount(price, rate, rounding)


# {
#   "責務": {"without_tax": "税込額から税抜額（円）を求める"},
#   "処理": ["price_with_tax・rate・rounding を検査する", "税込額 × 100 を (100 + 税率) で割り、端数処理する"],
#   "引数": {
#     "price_with_tax": "税込額（0 以上の整数の円）",
#     "rate": "税率の百分率（0 以上 100 以下の整数。省略時は 10）",
#     "rounding": "端数処理（floor・round・ceil。省略時は floor）"
#   },
#   "戻り値": {"result": "税抜額（整数の円）"},
#   "エラー": {
#     "TypeError": "price_with_tax または rate が整数でない（bool・小数を含む）",
#     "ValueError": "price_with_tax が負、rate が範囲外、rounding が不明な名前"
#   },
#   "補足": ["税抜額 = 税込額 ÷ (1 + 税率/100) を端数処理する。例: without_tax(1000) は 1000 ÷ 1.1 = 909.09 を切り捨てて 909"]
# }
def without_tax(price_with_tax, rate=10, rounding="floor") -> int:
    # 入力をすべて検査してから計算する
    _require_price(price_with_tax)
    _require_rate(rate)
    _require_rounding(rounding)
    # 税込額 ÷ (1 + 税率/100) は、税込額 × 100 ÷ (100 + 税率) と同じ値になる
    return _divide_and_round(price_with_tax * 100, 100 + rate, rounding)
