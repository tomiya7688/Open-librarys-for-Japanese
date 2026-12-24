# jp_ks_test.py
# 二標本のコルモゴロフ・スミルノフ検定を、標準ライブラリ（math）のみで実装する。

import math
from collections.abc import Iterable

# Kolmogorov 分布の級数の項数の上限
_KS_MAX_TERMS = 100
# 級数の打ち切り判定に使う項の絶対値の閾値
_KS_TOLERANCE = 1e-12


#
# {
#   "責務": { "_to_float_list": "入力の列を検証し、float の配列に変換する" },
#   "処理": [
#     "文字列・バイト列・反復不能な値を TypeError にする",
#     "各要素が bool・非数値なら TypeError にする",
#     "NaN・無限大を ValueError にする",
#     "空の列を ValueError にする"
#   ],
#   "引数": { "values": "検証する入力の列", "name": "エラー文に出す引数名" },
#   "戻り値": { "result": "変換後の float の配列（空でない）" },
#   "エラー": {
#     "TypeError": "列でない、または要素が数値でない・bool である",
#     "ValueError": "空の列、または NaN・無限大を含む"
#   }
# }
#
def _to_float_list(values, name):
    # 文字列とバイト列は要素が文字なので、実数の列として扱わない
    if isinstance(values, (str, bytes)) or not isinstance(values, Iterable):
        raise TypeError(f"{name} は実数の列である必要があります")

    result = []
    for v in values:
        # bool は int の下位型なので、先に除外する
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError(f"{name} の要素は数値である必要があります: {v!r}")
        f = float(v)
        # NaN や無限大は並べ替えと差の計算を壊すので除外する
        if not math.isfinite(f):
            raise ValueError(f"{name} に有限でない値があります: {v!r}")
        result.append(f)

    if not result:
        raise ValueError(f"{name} は空であってはいけません")
    return result


#
# {
#   "責務": { "_max_ecdf_gap": "両経験分布関数の差の最大絶対値を求める" },
#   "処理": [
#     "両標本の値をまとめて昇順に並べる",
#     "並んだ値を順に走査し、各時点の経験分布関数の値を数える",
#     "各時点での差の絶対値の最大を保持する"
#   ],
#   "引数": {
#     "xs": "空でない実数の配列（第一標本）",
#     "ys": "空でない実数の配列（第二標本）"
#   },
#   "戻り値": { "d": "両経験分布関数の差の最大絶対値（0 以上 1 以下）" },
#   "補足": [
#     "同じ値が複数あっても、その時点の値は走査の最後に数えた結果と一致する",
#     "返す値は両側の検定統計量 D である"
#   ]
# }
#
def _max_ecdf_gap(xs, ys):
    # 各標本を昇順に並べ替える
    xs_sorted = sorted(xs)
    ys_sorted = sorted(ys)
    n = len(xs_sorted)
    m = len(ys_sorted)

    # 両標本の値をまとめて昇順に走査する
    merged = sorted(xs_sorted + ys_sorted)

    i = 0
    j = 0
    d = 0.0
    for v in merged:
        # v 以下の値の個数を、それぞれの標本で数える
        while i < n and xs_sorted[i] <= v:
            i += 1
        while j < m and ys_sorted[j] <= v:
            j += 1
        gap = abs(i / n - j / m)
        if gap > d:
            d = gap
    return d


#
# {
#   "責務": { "_kolmogorov_q": "Kolmogorov 分布の上側確率 Q(λ) を級数で近似する" },
#   "処理": [
#     "λ が 0 の場合は 1.0 を返す",
#     "項 2 * (-1)^(k-1) * exp(-2 k^2 λ^2) を k = 1 から加算する",
#     "項の絶対値が 1e-12 以下になるか、100 項に達したら打ち切る",
#     "結果を 0 以上 1 以下に収める"
#   ],
#   "引数": { "lam": "検定統計量を補正したスケール λ（0 以上）" },
#   "戻り値": { "q": "Kolmogorov 分布の上側確率の近似値（0 以上 1 以下）" },
#   "補足": [
#     "打ち切り誤差や小さな λ での振動を抑えるため、結果を 0 以上 1 以下に収める"
#   ]
# }
#
def _kolmogorov_q(lam):
    # λ が 0 のときは分布の差がないので、p 値は 1.0 とする
    if lam == 0:
        return 1.0

    total = 0.0
    for k in range(1, _KS_MAX_TERMS + 1):
        # 交互に符号が変わる級数の k 項目
        term = 2.0 * (-1) ** (k - 1) * math.exp(-2.0 * k * k * lam * lam)
        total += term
        # 項が十分小さくなったら打ち切る
        if abs(term) <= _KS_TOLERANCE:
            break

    # 打ち切り誤差で確率の範囲を外れた場合に備えて収める
    return min(1.0, max(0.0, total))


#
# {
#   "責務": { "ks_two_sample": "二標本が同じ分布から来たかを KS 統計量と漸近 p 値で検定する" },
#   "処理": [
#     "x と y を検証して float の列に変換する",
#     "両経験分布関数の差の最大絶対値 D を求める",
#     "有効標本の大きさ n_e = n * m / (n + m) を求める",
#     "λ = (√n_e + 0.12 + 0.11 / √n_e) * D を求める",
#     "Kolmogorov 分布の級数で p 値を求める"
#   ],
#   "引数": {
#     "x": "空でない実数の列（第一標本）",
#     "y": "空でない実数の列（第二標本）"
#   },
#   "戻り値": {
#     "D": "両経験分布関数の差の最大絶対値（float）",
#     "p値": "漸近分布による近似 p 値（float、0 以上 1 以下）"
#   },
#   "エラー": {
#     "ValueError": "x または y が空、または NaN・無限大を含む",
#     "TypeError": "x または y が列でない、または要素が数値でない・bool である"
#   },
#   "補足": [
#     "p 値は漸近近似であり、小標本では厳密な p 値と異なる",
#     "D が 0 のときは λ も 0 となり、p 値は 1.0 になる"
#   ]
# }
#
def ks_two_sample(x, y):
    # 入力を検証して float の列にする
    xs = _to_float_list(x, "x")
    ys = _to_float_list(y, "y")

    n = len(xs)
    m = len(ys)

    # 経験分布関数の最大の差
    d = _max_ecdf_gap(xs, ys)

    # 有効標本の大きさ
    n_e = n * m / (n + m)
    sqrt_ne = math.sqrt(n_e)

    # Kolmogorov 分布に当てはめるためのスケール
    lam = (sqrt_ne + 0.12 + 0.11 / sqrt_ne) * d
    p = _kolmogorov_q(lam)

    return float(d), float(p)
