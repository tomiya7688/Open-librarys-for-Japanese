"""数値の点群から、周囲より密度が低い点を局所外れ値因子（LOF）で見つける（標準ライブラリの math のみ）。

距離はユークリッド距離を自前で計算する。式は Breunig, Kriegel, Ng, Sander（2000）の LOF を自前で書く。
"""

import math

# 局所密度の逆数（平均到達距離）の下限。同じ位置の点が多い場合の 0 除算と無限大を避ける
_MIN_REACH_DIST = 1e-12


# {
#   "責務": {"_euclidean": "2 つの点のユークリッド距離を計算する"},
#   "処理": [
#     "各座標の差を二乗して合計する",
#     "合計の平方根を返す"
#   ],
#   "引数": {
#     "a": "点の座標の tuple（float の並び）",
#     "b": "点の座標の tuple（a と同じ次元）"
#   },
#   "戻り値": {"distance": "ユークリッド距離（0 以上の float）"},
#   "補足": ["次元の一致は呼び出し元の公開関数で確かめる"]
# }
def _euclidean(a, b):
    # 各座標の差の二乗を足し合わせる
    total = 0.0
    for x, y in zip(a, b):
        diff = x - y
        total += diff * diff
    return math.sqrt(total)


# {
#   "責務": {"_k_neighborhood": "1 つの点の k 距離と k 近傍を求める"},
#   "処理": [
#     "自分以外の点の距離を昇順に並べ、k 番目の距離を k 距離とする",
#     "k 距離以下の距離にある点を全て近傍に含める（同距離の点も含むため k 個を超えることがある）"
#   ],
#   "引数": {
#     "row": "点 i から全ての点までの距離の list（自分自身の位置も含む）",
#     "i": "対象の点の番号（0 始まり）",
#     "k": "近傍の基準となる番号（1 以上、点の数より小さい）"
#   },
#   "戻り値": {
#     "kdist": "k 距離（float）",
#     "neighbors": "近傍の点の番号の list（自分自身は含まない）"
#   },
#   "補足": ["k は呼び出し元で範囲を検査してから渡す"]
# }
def _k_neighborhood(row, i, k):
    # 自分以外の距離だけを昇順に並べる
    sorted_dists = sorted(row[j] for j in range(len(row)) if j != i)
    # k 番目の距離を k 距離とする
    kdist = sorted_dists[k - 1]
    # k 距離以下の点を全て近傍にする（同距離の点を含める）
    neighbors = [j for j in range(len(row)) if j != i and row[j] <= kdist]
    return kdist, neighbors


# {
#   "責務": {"_lof_scores": "全ての点の LOF 値を計算する"},
#   "処理": [
#     "全点の組の距離を求める",
#     "各点の k 距離と k 近傍を求める",
#     "近傍の各点への到達可能距離 max(k 距離, 距離) の平均から局所密度（平均到達距離の逆数）を求める。平均到達距離は 1e-12 で下限する",
#     "各点の近傍の局所密度の平均を、その点の局所密度で割って LOF とする"
#   ],
#   "引数": {
#     "rows": "点の座標の tuple の list（次元は揃っている前提）",
#     "k": "近傍の基準となる番号（1 以上、点の数より小さい）"
#   },
#   "戻り値": {"scores": "点の順番どおりの LOF の list[float]"},
#   "補足": [
#     "近傍の数は k 以上になるため、0 除算は起きない",
#     "全点が同じ位置のときは全ての LOF が 1.0 になる"
#   ]
# }
def _lof_scores(rows, k):
    n = len(rows)
    # 全ての点の組の距離を前もって求める（dist[i][j] は点 i と点 j の距離）
    dist = [[_euclidean(rows[i], rows[j]) for j in range(n)] for i in range(n)]

    # 各点の k 距離と k 近傍
    kdists = []
    neighbors = []
    for i in range(n):
        kdist, nb = _k_neighborhood(dist[i], i, k)
        kdists.append(kdist)
        neighbors.append(nb)

    # 各点の局所密度。近傍 j への到達可能距離 max(k 距離(j), 距離(i, j)) の平均の逆数
    lrd = []
    for i in range(n):
        total = sum(max(kdists[j], dist[i][j]) for j in neighbors[i])
        mean_reach = total / len(neighbors[i])
        # 同じ位置の点が多いと平均到達距離が 0 になるため、下限を設けて無限大の密度を避ける
        lrd.append(1.0 / max(mean_reach, _MIN_REACH_DIST))

    # LOF は近傍の局所密度の平均を、自分の局所密度で割った値
    scores = []
    for i in range(n):
        nb = neighbors[i]
        neighbor_mean = sum(lrd[j] for j in nb) / len(nb)
        scores.append(float(neighbor_mean / lrd[i]))
    return scores


# {
#   "責務": {"_check_points": "points が数値の点の列であることを確かめ、float の tuple の list にする"},
#   "処理": [
#     "points と各点が list か tuple でなければ TypeError を送出する",
#     "各座標が int か float（bool を除く）でなければ TypeError を送出する",
#     "点が 1 つ以上あるとき、次元が 0 なら ValueError を送出する",
#     "次元が揃っていなければ ValueError を送出する",
#     "NaN や無限大を含めば ValueError を送出する"
#   ],
#   "引数": {"points": "点の列。各点は座標の list か tuple"},
#   "戻り値": {"rows": "座標を float にした tuple の list"},
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "次元が揃わない、次元が 0、または NaN・無限大を含む"
#   },
#   "補足": ["空の points は有効な入力として扱い、点の数の検査は呼び出し元で行う"]
# }
def _check_points(points):
    # list と tuple 以外は受け付けない
    if not isinstance(points, (list, tuple)):
        raise TypeError("points は list または tuple である必要があります")
    rows = []
    for point in points:
        if not isinstance(point, (list, tuple)):
            raise TypeError("各点は list または tuple である必要があります")
        row = []
        for value in point:
            # bool は数値として扱わず拒否する
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("座標は int または float である必要があります")
            row.append(float(value))
        rows.append(tuple(row))

    if rows:
        dim = len(rows[0])
        # 次元が 0 の点では距離が定義できないため拒否する
        if dim == 0:
            raise ValueError("点の次元は 1 以上である必要があります")
        # 全ての点の次元を最初の点に合わせる
        for row in rows:
            if len(row) != dim:
                raise ValueError("全ての点の次元が同じである必要があります")
        # NaN と無限大は距離の計算を壊すため拒否する
        for row in rows:
            for value in row:
                if not math.isfinite(value):
                    raise ValueError("座標は有限な数である必要があります")
    return rows


# {
#   "責務": {"_check_k": "近傍の基準 k の型と範囲を確かめる"},
#   "処理": [
#     "k が int（bool を除く）でなければ TypeError を送出する",
#     "k が 1 未満、または点の数以上なら ValueError を送出する"
#   ],
#   "引数": {
#     "k": "近傍の基準となる番号",
#     "n_points": "点の数"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "k が int でない（bool を含む）",
#     "ValueError": "k が 1 未満、または点の数以上"
#   },
#   "補足": ["k は点の数より小さい必要があるため、点が 1 つだけなら常に ValueError になる"]
# }
def _check_k(k, n_points) -> None:
    # bool は int の部分類だが、フラグを数として渡した誤りを防ぐため拒否する
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k は int である必要があります")
    if not (1 <= k < n_points):
        raise ValueError("k は 1 以上で、点の数より小さい必要があります")


# {
#   "責務": {"_check_threshold": "threshold の型と値を確かめる"},
#   "処理": [
#     "threshold が int か float（bool を除く）でなければ TypeError を送出する",
#     "threshold が NaN なら ValueError を送出する"
#   ],
#   "引数": {"threshold": "外れ値と判定する LOF の下限"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "threshold が数値でない（bool を含む）",
#     "ValueError": "threshold が NaN"
#   },
#   "補足": ["無限大の threshold は有効とし、外れ値は 0 件になる"]
# }
def _check_threshold(threshold) -> None:
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は int または float である必要があります")
    # NaN は比較が常に偽になるため、判定の前に拒否する
    if math.isnan(threshold):
        raise ValueError("threshold は NaN にできません")


# {
#   "責務": {"local_outlier_factor": "各点の局所外れ値因子（LOF）を計算する"},
#   "処理": [
#     "points と k の型と範囲を確かめる",
#     "全点の距離から k 距離、到達可能距離、局所密度を求め、LOF とする"
#   ],
#   "引数": {
#     "points": "同じ次元の数値の点の列（各点は座標の list か tuple）",
#     "k": "近傍の基準となる番号（1 以上、点の数より小さい。既定 5）"
#   },
#   "戻り値": {
#     "scores": "点の順番どおりの LOF の list[float]（1 付近が普通、大きいほど外れ値）"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "次元が揃わない、NaN や無限大を含む、または k が範囲外"
#   },
#   "補足": [
#     "距離はユークリッド距離",
#     "同じ位置の点が多い場合は、平均到達距離を 1e-12 で下限して有限の値を返す"
#   ]
# }
def local_outlier_factor(points, k=5):
    # 点の列の型と次元を先に確かめる
    rows = _check_points(points)
    # k は点の数に対して範囲を確かめる
    _check_k(k, len(rows))
    return _lof_scores(rows, k)


# {
#   "責務": {"outlier_indices": "LOF が threshold を超える点の番号を返す"},
#   "処理": [
#     "threshold の型と値を確かめる",
#     "local_outlier_factor で各点の LOF を求める",
#     "LOF が threshold より大きい点の番号（0 始まり、昇順）を返す"
#   ],
#   "引数": {
#     "points": "同じ次元の数値の点の列（各点は座標の list か tuple）",
#     "k": "近傍の基準となる番号（1 以上、点の数より小さい。既定 5）",
#     "threshold": "外れ値と判定する LOF の下限（既定 1.5。超えたものだけを返す）"
#   },
#   "戻り値": {
#     "indices": "LOF が threshold を超える点の番号の list[int]（昇順）"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "次元が揃わない、NaN や無限大を含む、k が範囲外、または threshold が NaN"
#   },
#   "補足": ["threshold と同じ値は外れ値に含めない（超える場合だけ含める）"]
# }
def outlier_indices(points, k=5, threshold=1.5):
    # threshold を先に確かめ、計算の後で失敗しないようにする
    _check_threshold(threshold)
    scores = local_outlier_factor(points, k=k)
    return [i for i, score in enumerate(scores) if score > threshold]
