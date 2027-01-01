"""Cliff の delta（効果量）を求める標準ライブラリだけの実装。"""

import math
import numbers


# {
#   "責務": "数値の列を検証し、検証済みのリストとして返す",
#   "処理": "反復可能か、空でないか、各要素が bool を除く実数で有限かを順に確かめる",
#   "引数": {
#     "values": "検証する値の列。リストやタプルなど",
#     "name": "エラーメッセージに使う引数名"
#   },
#   "戻り値": "検証済みの値を入れたリスト",
#   "エラー": {
#     "TypeError": "列でない、反復できない、または要素が bool を含む非実数の場合",
#     "ValueError": "列が空、または要素が nan か inf の場合"
#   },
#   "補足": "文字列とバイト列は要素が数値にならないため TypeError にする"
# }
def _validate_sample(values, name):
    # 文字列とバイト列は反復できても数値の列ではないので先に弾く。
    if isinstance(values, (str, bytes)):
        raise TypeError(f"{name} は数値の列である必要があります")
    try:
        items = list(values)
    except TypeError:
        raise TypeError(f"{name} は反復可能な数値の列である必要があります") from None
    if not items:
        raise ValueError(f"{name} は空であってはなりません")
    for value in items:
        # bool は int の一種だが、数値として扱わない。
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise TypeError(f"{name} の要素は実数である必要があります: {value!r}")
        # 整数と有理数は常に有限なので、nan と inf の判定を省く。
        if not isinstance(value, numbers.Rational) and not math.isfinite(value):
            raise ValueError(f"{name} の要素は有限である必要があります: {value!r}")
    return items


# {
#   "責務": "二つの標本の大小関係を Cliff の delta として求める",
#   "処理": "全組 (x_i, y_j) を比べ、x_i > y_j の数と x_i < y_j の数を整数で数えてから n·m で割る",
#   "引数": {
#     "x": "空でない実数の列",
#     "y": "空でない実数の列"
#   },
#   "戻り値": "(#(x_i > y_j) − #(x_i < y_j)) / (n·m) の浮動小数点数。範囲は -1.0 から 1.0",
#   "エラー": {
#     "TypeError": "x または y が数値の列でない場合。bool の要素を含む場合も含む",
#     "ValueError": "x または y が空、または nan か inf を含む場合"
#   },
#   "補足": "同じ値の組は寄与 0 とする。計算量は O(n·m) で、大きな入力の高速化は行わない"
# }
def cliffs_delta(x, y):
    xs = _validate_sample(x, "x")
    ys = _validate_sample(y, "y")

    # 割る前に整数で数えて、丸め誤差を避ける。
    greater = 0
    less = 0
    for a in xs:
        for b in ys:
            if a > b:
                greater += 1
            elif a < b:
                less += 1

    return (greater - less) / (len(xs) * len(ys))
