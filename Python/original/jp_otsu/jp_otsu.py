"""Otsu の方法で、数値の列を 2 群に分ける閾値を求める（標準ライブラリの bisect と math のみ）。

値の範囲をビンに等分してヒストグラムを作り、各ビンの境界で群間分散を計算して、最大になる境界を閾値にする。式は大津展之（1979）の方法を自前で書く。
"""

import bisect
import math


# {
#   "責務": {"_check_bins": "ビン数が 2 以上の int であることを確かめる"},
#   "処理": [
#     "bool と int 以外の型は TypeError を送出する",
#     "2 未満は ValueError を送出する"
#   ],
#   "引数": {"bins": "検査するビン数"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "2 未満である"
#   },
#   "補足": ["bool は int のサブクラスなので、先に弾く"]
# }
def _check_bins(bins) -> None:
    # bool は数値として扱わない
    if isinstance(bins, bool) or not isinstance(bins, int):
        raise TypeError("bins は int である必要があります")
    if bins < 2:
        raise ValueError("bins は 2 以上である必要があります")


# {
#   "責務": {"_check_values": "values が有限な数の list か tuple であることを確かめ、float の list に変換する"},
#   "処理": [
#     "list または tuple でなければ TypeError を送出する",
#     "空なら ValueError を送出する",
#     "要素が bool・int・float 以外なら TypeError を送出する",
#     "要素が NaN・無限大、または float に変換できない大きさなら ValueError を送出する"
#   ],
#   "引数": {"values": "検査する数値の列"},
#   "戻り値": {"numbers": "値を float にした list（元の順序を保つ）"},
#   "エラー": {
#     "TypeError": "list・tuple でない、または要素が数値でない",
#     "ValueError": "空である、または要素が有限でない"
#   },
#   "補足": ["float 変換で OverflowError になる巨大な int は、有限でない値として ValueError にする"]
# }
def _check_values(values) -> list:
    # list と tuple だけを列として受け付ける
    if not isinstance(values, (list, tuple)):
        raise TypeError("values は list か tuple である必要があります")
    if len(values) == 0:
        raise ValueError("values は空であってはいけません")
    numbers = []
    for value in values:
        # bool は数値として扱わない
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("values の要素は int か float である必要があります")
        try:
            number = float(value)
        except OverflowError:
            raise ValueError("values に有限でない値があります")
        # NaN と無限大は範囲の計算ができないので拒否する
        if not math.isfinite(number):
            raise ValueError("values に有限でない値（NaN・無限大）があります")
        numbers.append(number)
    return numbers


# {
#   "責務": {"_threshold": "検査済みの数値の列から、群間分散が最大になる閾値を求める"},
#   "処理": [
#     "最小値と最大値が同じなら、その値を閾値として返す",
#     "値の範囲をビン数で等分し、ビンの右端の値を境界の list にする（最後の境界は最大値）",
#     "各値を、bisect で境界に対応するビンへ振り分けて度数を数える",
#     "境界ごとに低群と高群の度数と平均（ビンの番号 + 0.5 を使う）から群間分散を求める",
#     "群間分散が最大の境界のうち最も小さいものを閾値として返す"
#   ],
#   "引数": {
#     "numbers": "検査済みの float の list（空ではない）",
#     "bins": "ビン数（2 以上の int を前提とする）"
#   },
#   "戻り値": {"threshold": "閾値（float）"},
#   "補足": [
#     "ビン番号 + 0.5 は、ビンの中心を範囲の幅で割った値に比例するため、最大の位置は変わらない",
#     "境界の値 x 以下が低群になるため、split_by_otsu の分割と一致する",
#     "最小値と最大値が異なるとき、両端のビンは必ず空でないため分散は 0 を超える"
#   ]
# }
def _threshold(numbers, bins) -> float:
    lo = min(numbers)
    hi = max(numbers)
    # 全ての値が同じなら、その値を閾値にする
    if lo == hi:
        return lo

    # 0 除算と幅の溢れを避けるため、幅は hi / bins - lo / bins で求める
    width = hi / bins - lo / bins
    # 最後の境界は最大値そのものにして、全ての値が範囲に入るようにする
    edges = [lo + (k + 1) * width for k in range(bins - 1)] + [hi]

    # 度数を数える。bisect_left は edges[i-1] < x <= edges[i] となるビン i を返す
    counts = [0] * bins
    for x in numbers:
        counts[bisect.bisect_left(edges, x)] += 1

    total = len(numbers)
    total_sum = sum(c * (i + 0.5) for i, c in enumerate(counts))

    best_k = 0
    best_score = -1.0
    w0 = 0
    s0 = 0.0
    # 境界 k で、ビン 0..k を低群、ビン k+1 以降を高群とする
    for k in range(bins - 1):
        w0 += counts[k]
        s0 += counts[k] * (k + 0.5)
        w1 = total - w0
        # 片方の群が空の境界は分割として意味がないので飛ばす
        if w0 == 0 or w1 == 0:
            continue
        mu0 = s0 / w0
        mu1 = (total_sum - s0) / w1
        # 群間分散（全体の分散に比例する値の、群間の部分）
        score = w0 * w1 * (mu0 - mu1) ** 2
        # 同点では先に現れた（小さい）境界を採る
        if score > best_score:
            best_score = score
            best_k = k
    return edges[best_k]


# {
#   "責務": {"otsu_threshold": "数値の列を 2 群に分ける閾値（Otsu の方法）を求める"},
#   "処理": [
#     "bins と values を検査する",
#     "値の範囲を bins 個のビンに等分し、群間分散が最大になるビンの右端の値を閾値として返す"
#   ],
#   "引数": {
#     "values": "数値の list または tuple（int と float のみ、空・NaN・無限大は不可）",
#     "bins": "ヒストグラムのビン数（2 以上の int）。既定値は 256"
#   },
#   "戻り値": {"threshold": "閾値（float）。全ての値が同じなら、その値"},
#   "エラー": {
#     "TypeError": "values が list・tuple でない、要素が数値でない、bins が int でない、または bool",
#     "ValueError": "values が空または有限でない、bins が 2 未満"
#   },
#   "補足": ["分割は split_by_otsu を使う。閾値以下が低群になる"]
# }
def otsu_threshold(values, bins=256) -> float:
    _check_bins(bins)
    numbers = _check_values(values)
    return _threshold(numbers, bins)


# {
#   "責務": {"split_by_otsu": "数値の列を Otsu の閾値で低群と高群に分ける"},
#   "処理": [
#     "bins と values を検査し、閾値を求める",
#     "閾値以下の値を低群、閾値を超える値を高群として、元の順序のまま list にする"
#   ],
#   "引数": {
#     "values": "数値の list または tuple（otsu_threshold と同じ規則）",
#     "bins": "ヒストグラムのビン数（2 以上の int）。既定値は 256"
#   },
#   "戻り値": {
#     "low": "閾値以下の値の list（元の要素のまま）",
#     "high": "閾値を超える値の list（元の要素のまま）"
#   },
#   "エラー": {
#     "TypeError": "otsu_threshold と同じ",
#     "ValueError": "otsu_threshold と同じ"
#   },
#   "補足": ["全ての値が同じなら、低群が全て、高群が空になる"]
# }
def split_by_otsu(values, bins=256) -> tuple:
    _check_bins(bins)
    numbers = _check_values(values)
    threshold = _threshold(numbers, bins)
    # 比較は検査済みの float の値で行い、ヒストグラムの振り分けと同じ基準にする。結果には元の要素を入れる
    low = [v for v, f in zip(values, numbers) if f <= threshold]
    high = [v for v, f in zip(values, numbers) if f > threshold]
    return low, high
