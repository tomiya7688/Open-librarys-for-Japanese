"""動的時間伸縮（DTW）で、長さの違う二つの数値列の距離と対応経路を求める（標準ライブラリの math のみ）。

Sakoe と Chiba（1978）の DTW を自前で書く。局所距離は絶対値の差、帯の制約は Sakoe-Chiba band で、window で指定する。
"""

import math


# {
#   "責務": {"_check_series": "列が数値だけからなる list か tuple であることを確かめ、float の list にする"},
#   "処理": [
#     "list でも tuple でもなければ TypeError を送出する",
#     "空の列なら ValueError を送出する",
#     "要素が bool、または int と float 以外なら TypeError を送出する",
#     "要素が NaN、無限大、または float にできない大きさなら ValueError を送出する",
#     "検査を通った要素を float に変換した list を返す"
#   ],
#   "引数": {
#     "series": "検査する列（list または tuple）",
#     "name": "エラー文に出す引数名（a または b）"
#   },
#   "戻り値": {"values": "float に変換した要素の list"},
#   "エラー": {
#     "TypeError": "列が list でも tuple でもない、または要素が数値でない（bool を含む）",
#     "ValueError": "列が空、または要素が NaN・無限大・float にできない大きさ"
#   },
#   "補足": ["int の大きすぎる値は float に変換できないため、ValueError にする"]
# }
def _check_series(series, name):
    # list と tuple だけを列として受け付ける（str は数値の列ではないので拒否する）
    if not isinstance(series, (list, tuple)):
        raise TypeError(f"{name} は list または tuple である必要があります")
    # 空の列では距離を定義できない
    if len(series) == 0:
        raise ValueError(f"{name} は空であってはいけません")
    values = []
    for value in series:
        # bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} の要素は int または float である必要があります")
        try:
            number = float(value)
        except OverflowError:
            # 巨大な int は float にできないため、有限な数として扱えない
            raise ValueError(f"{name} の要素が大きすぎます")
        # NaN と無限大は距離の計算を壊すため拒否する
        if not math.isfinite(number):
            raise ValueError(f"{name} の要素は有限な数である必要があります")
        values.append(number)
    return values


# {
#   "責務": {"_check_window": "window の型と範囲を確かめる"},
#   "処理": [
#     "None なら制約なしとして None を返す",
#     "bool または int 以外なら TypeError を送出する",
#     "0 未満なら ValueError を送出する",
#     "検査を通った window を返す"
#   ],
#   "引数": {"window": "帯の幅（None または 0 以上の int）"},
#   "戻り値": {"window": "検査を通った window（None はそのまま）"},
#   "エラー": {
#     "TypeError": "window が None でも int でもない、または bool",
#     "ValueError": "window が負の数"
#   },
#   "補足": ["float の 1.0 も int ではないため TypeError にする"]
# }
def _check_window(window):
    # None は帯の制約が無いことを表す
    if window is None:
        return None
    if isinstance(window, bool) or not isinstance(window, int):
        raise TypeError("window は int または None である必要があります")
    if window < 0:
        raise ValueError("window は 0 以上である必要があります")
    return window


# {
#   "責務": {"_prepare": "二つの列と window から、DP に使う列と帯の幅を用意する"},
#   "処理": [
#     "a と b をそれぞれ検査し、float の list にする",
#     "window を検査する",
#     "帯の幅を max(window, |len(a) - len(b)|) にする（window が None なら制約なし）"
#   ],
#   "引数": {
#     "a": "一つ目の数値列",
#     "b": "二つ目の数値列",
#     "window": "帯の幅（None または 0 以上の int）"
#   },
#   "戻り値": {
#     "xs": "a を float にした list",
#     "ys": "b を float にした list",
#     "band": "実際に使う帯の幅（int）"
#   },
#   "エラー": {
#     "TypeError": "列または window の型が仕様と違う",
#     "ValueError": "列が空・不正な値、または window が負"
#   },
#   "補足": [
#     "長さの差より小さい window は、長さの差まで広げる（終点に届けるため）",
#     "window が None のときは max(len(a), len(b)) を帯の幅にし、全体を含める"
#   ]
# }
def _prepare(a, b, window):
    xs = _check_series(a, "a")
    ys = _check_series(b, "b")
    window = _check_window(window)
    # 制約なしの場合は、どの (i, j) も帯に入る大きさにする
    if window is None:
        band = max(len(xs), len(ys))
    else:
        # 長さが違うと終点 (n, m) が帯の外になるため、長さの差まで広げる
        band = max(window, abs(len(xs) - len(ys)))
    return xs, ys, band


# {
#   "責務": {"_cost_matrix": "累積距離の表を帯の内側だけ埋める"},
#   "処理": [
#     "(n+1) x (m+1) の表を inf で作り、表の [0][0] を 0 にする",
#     "1 から始まる (i, j) について |i - j| が帯の幅以下の所だけ計算する",
#     "局所距離 |a[i-1] - b[j-1]| に、左上・上・左の最小の累積距離を足す"
#   ],
#   "引数": {
#     "xs": "a の float の list",
#     "ys": "b の float の list",
#     "band": "帯の幅（int）"
#   },
#   "戻り値": {"table": "累積距離の表（list の list、帯の外は inf）"},
#   "補足": [
#     "帯の外は inf のままにして、経路に使われないようにする",
#     "表の全体は O(n * m) の記憶を使う"
#   ]
# }
def _cost_matrix(xs, ys, band):
    n = len(xs)
    m = len(ys)
    inf = float("inf")
    # 行 0 と列 0 は inf にして、始点 [0][0] だけを 0 として扱う
    table = [[inf] * (m + 1) for _ in range(n + 1)]
    table[0][0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            # 帯の外の組は経路に使わない
            if abs(i - j) > band:
                continue
            # 局所距離は絶対値の差
            local = abs(xs[i - 1] - ys[j - 1])
            # 左上・上・左のうち最小の累積距離に局所距離を足す
            table[i][j] = local + min(table[i - 1][j - 1], table[i - 1][j], table[i][j - 1])
    return table


# {
#   "責務": {"dtw_distance": "二つの数値列の DTW 距離（累積距離の最小値）を求める"},
#   "処理": [
#     "_prepare で列と帯の幅を検査して用意する",
#     "_cost_matrix で帯の内側の累積距離の表を作る",
#     "終点 (n, m) の累積距離を float にして返す",
#     "有限の範囲を超えた場合は ValueError を送出する"
#   ],
#   "引数": {
#     "a": "一つ目の数値列（list または tuple）",
#     "b": "二つ目の数値列（list または tuple）",
#     "window": "帯の幅（None なら制約なし、0 以上の int）"
#   },
#   "戻り値": {"distance": "累積距離の最小値（float）"},
#   "エラー": {
#     "TypeError": "列が list でも tuple でもない、要素が数値でない（bool を含む）、または window の型が違う",
#     "ValueError": "列が空、要素が NaN・無限大、window が負、または距離が有限の範囲を超える"
#   },
#   "補足": [
#     "同じ列、または同じ要素を繰り返した列の距離は 0.0 になる",
#     "window を超える組は経路に使わない（Sakoe-Chiba band）"
#   ]
# }
def dtw_distance(a, b, window=None):
    xs, ys, band = _prepare(a, b, window)
    table = _cost_matrix(xs, ys, band)
    distance = table[len(xs)][len(ys)]
    # 値が大きすぎて inf になった場合は、有限の距離として返せない
    if math.isinf(distance):
        raise ValueError("距離が有限の範囲を超えました")
    return float(distance)


# {
#   "責務": {"dtw_path": "DTW 距離と、対応する (a の番号, b の番号) の経路を求める"},
#   "処理": [
#     "_prepare で列と帯の幅を検査して用意する",
#     "_cost_matrix で累積距離の表を作る",
#     "終点 (n, m) から始点へ、左上・上・左の順で累積距離が最小の方へ戻る",
#     "同点のときは先に調べた方（対角、上、左の順）を採る",
#     "戻った経路を始点から終点の順に並べ、0 始まりの組の list にする"
#   ],
#   "引数": {
#     "a": "一つ目の数値列（list または tuple）",
#     "b": "二つ目の数値列（list または tuple）",
#     "window": "帯の幅（None なら制約なし、0 以上の int）"
#   },
#   "戻り値": {
#     "distance": "累積距離の最小値（float）",
#     "path": "(a の番号, b の番号) の tuple の list。始点 (0, 0) から終点 (n-1, m-1) まで"
#   },
#   "エラー": {
#     "TypeError": "列が list でも tuple でもない、要素が数値でない（bool を含む）、または window の型が違う",
#     "ValueError": "列が空、要素が NaN・無限大、window が負、または距離が有限の範囲を超える"
#   },
#   "補足": [
#     "経路は単調で、各組の番号は前の組から 0 か 1 ずつ増える",
#     "経路上の局所距離の和は distance と一致する"
#   ]
# }
def dtw_path(a, b, window=None):
    xs, ys, band = _prepare(a, b, window)
    n = len(xs)
    m = len(ys)
    table = _cost_matrix(xs, ys, band)
    distance = table[n][m]
    if math.isinf(distance):
        raise ValueError("距離が有限の範囲を超えました")

    # 終点から始点へ戻る。表の番号（1 始まり）で持つ
    i, j = n, m
    steps = [(i, j)]
    while (i, j) != (1, 1):
        # 同点の優先順は、対角、上、左の順（先に見たものを採る）
        candidates = [(i - 1, j - 1), (i - 1, j), (i, j - 1)]
        best = candidates[0]
        best_value = table[best[0]][best[1]]
        for cand in candidates[1:]:
            # 厳密に小さい時だけ入れ替えるので、同点は先に見た方が残る
            if table[cand[0]][cand[1]] < best_value:
                best = cand
                best_value = table[cand[0]][cand[1]]
        i, j = best
        steps.append((i, j))

    # 戻った順は終点からなので、始点から終点の順に直す。表の番号を 0 始まりに変換する
    path = [(si - 1, sj - 1) for si, sj in reversed(steps)]
    return float(distance), path
