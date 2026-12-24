import math


# {
#   "責務": { "mann_whitney_u": "2つの独立な標本の順位に基づいて、マン・ホイットニーのU統計量と正規近似による両側p値を計算する" },
#   "処理": [
#     "x と y を配列に変換し、空でないことを検証する",
#     "両標本を結合して値で昇順に並べる",
#     "同じ値の並びを同順位とし、平均順位を与える",
#     "x の順位和から U = R_x - n1(n1+1)/2 を求める",
#     "同順位の補正を含む分散を求める",
#     "連続補正を加えた z 値から両側p値を math.erfc で求める",
#     "全要素が同じで分散が0の場合はp値を1.0にする"
#   ],
#   "引数": {
#     "x": "1つ目の標本（1要素以上の数値の反復可能オブジェクト）",
#     "y": "2つ目の標本（1要素以上の数値の反復可能オブジェクト）"
#   },
#   "戻り値": {
#     "u": "x に対する U 統計量（同順位があるため小数になる場合がある）",
#     "p": "正規近似（連続補正あり）による両側p値。小標本の厳密確率ではない"
#   },
#   "エラー": {
#     "ValueError": "x または y が空の場合"
#   },
#   "補足": [
#     "y に対する U は n1*n2 - U になる",
#     "p値は正規近似であり、小標本では厳密確率と一致しない",
#     "標準ライブラリのみを使用する"
#   ]
# }
def mann_whitney_u(x, y):
    # 入力を配列に変換する
    xs = list(x)
    ys = list(y)
    n1 = len(xs)
    n2 = len(ys)
    # 空の標本は検定できないため例外にする
    if n1 == 0 or n2 == 0:
        raise ValueError("x と y は 1 要素以上必要です")
    n = n1 + n2

    # 各要素に標本の種類（x は 0、y は 1）を付けて結合し、値で昇順に並べる
    combined = [(v, 0) for v in xs] + [(v, 1) for v in ys]
    combined.sort(key=lambda item: item[0])

    # 全要素が同じ場合は分散が0になるため、p値を1.0とする
    all_equal = combined[0][0] == combined[-1][0]

    rank_sum_x = 0.0
    # 同順位の分散補正に使う Σ(t^3 - t)。整数で計算する
    tie_term = 0
    i = 0
    while i < n:
        # 同じ値が続く区間 [i, j) を探す
        j = i
        while j < n and combined[j][0] == combined[i][0]:
            j += 1
        # 1始まりの順位 i+1 〜 j の平均が、この区間の同順位の順位になる
        avg_rank = (i + 1 + j) / 2.0
        t = j - i
        tie_term += t ** 3 - t
        # 区間内の x の要素に同順位の平均順位を加算する
        for k in range(i, j):
            if combined[k][1] == 0:
                rank_sum_x += avg_rank
        i = j

    # x 側の U 統計量
    u = rank_sum_x - n1 * (n1 + 1) / 2.0

    if all_equal:
        return u, 1.0

    # 帰無仮説の下での U の平均
    mu = n1 * n2 / 2.0
    # 同順位の補正を含む U の分散
    var = n1 * n2 / 12.0 * ((n + 1) - tie_term / (n * (n - 1)))
    if var <= 0.0:
        return u, 1.0

    # 連続補正: |U - μ| から 0.5 を引く（負になる場合は 0 とする）
    corrected = max(0.0, abs(u - mu) - 0.5)
    z = corrected / math.sqrt(var)

    # 標準正規分布の両側確率: P(|Z| >= z) = erfc(z / √2)
    p = math.erfc(z / math.sqrt(2.0))
    return u, p
