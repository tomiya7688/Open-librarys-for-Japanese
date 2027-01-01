# ケンドールの一致係数 W を求める処理を置くモジュールです。
# 標準ライブラリの fractions のみを使い、途中計算を有理数で行います。

from fractions import Fraction


# {
#   "責務": { "kendall_w": "評価者ごとの順位から、順位の一致度 W を 0 以上 1 以下の float で返す" },
#   "処理": [
#     "rankings が list または tuple であることを確認する",
#     "評価者が 2 人以上であることを確認する",
#     "各評価者の順位が list または tuple で、長さが同じであることを確認する",
#     "対象の数 n が 2 以上であることを確認する",
#     "各順位が bool でない整数で、1 以上 n 以下であることを確認する",
#     "対象ごとの順位和 R_i を求める",
#     "順位和の平均 R̄ を有理数で求める",
#     "S = Σ(R_i − R̄)² を有理数で求める",
#     "W = 12S / (m²(n³ − n)) を求め、float に変換して返す"
#   ],
#   "引数": {
#     "rankings": "評価者ごとの順位の列。各要素は長さ n の 1 始まりの整数の列"
#   },
#   "戻り値": { "W": "ケンドールの一致係数。全員の順位が一致すると 1.0" },
#   "エラー": {
#     "TypeError": "rankings、または各評価者の順位が list・tuple でない。順位が bool や整数以外",
#     "ValueError": "評価者が 2 人未満、対象が 2 つ未満、順位の長さが一致しない、順位が 1 以上 n 以下の範囲外"
#   },
#   "補足": [
#     "同順位の補正は行わない。同じ値の順位が含まれても、そのまま順位和に加える",
#     "途中計算を Fraction で行うため、全員が完全に一致する場合は誤差なく 1.0 になる",
#     "順位が 1 から n までの並べ替えであることは確認しない（設計書の規則どおり範囲のみ確認する）"
#   ]
# }
def kendall_w(rankings):
    # 引数の型を確認する
    if not isinstance(rankings, (list, tuple)):
        raise TypeError("rankings は list または tuple である必要があります")

    # 評価者の人数 m を確認する
    m = len(rankings)
    if m < 2:
        raise ValueError("評価者は 2 人以上必要です")

    # 各評価者の順位の型と長さを確認し、対象の数 n を決める
    for ranking in rankings:
        if not isinstance(ranking, (list, tuple)):
            raise TypeError("各評価者の順位は list または tuple である必要があります")

    n = len(rankings[0])
    for ranking in rankings:
        if len(ranking) != n:
            raise ValueError("評価者ごとの順位の長さが一致しません")

    if n < 2:
        raise ValueError("対象は 2 つ以上必要です")

    # 順位の要素を確認しながら、対象ごとの順位和 R_i を求める
    rank_sums = [0] * n
    for ranking in rankings:
        for i, rank in enumerate(ranking):
            if isinstance(rank, bool) or not isinstance(rank, int):
                raise TypeError("順位は整数である必要があります")
            if rank < 1 or rank > n:
                raise ValueError("順位は 1 以上 n 以下である必要があります")
            rank_sums[i] += rank

    # 順位和の平均 R̄ を有理数で求める
    mean_rank_sum = Fraction(sum(rank_sums), n)

    # 偏差の二乗和 S を有理数で求める
    s = Fraction(0)
    for rank_sum in rank_sums:
        deviation = rank_sum - mean_rank_sum
        s += deviation * deviation

    # W = 12S / (m²(n³ − n)) を求めて float で返す
    denominator = m * m * (n * n * n - n)
    w = Fraction(12) * s / denominator
    return float(w)
