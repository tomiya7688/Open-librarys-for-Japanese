# 順位相関係数を計算するモジュールです。
# 標準ライブラリだけを使い、スピアマンの順位相関係数とケンドールの τ-b を求めます。

import math


# {
#   "責務": { "_validate_pair": "二つの数列を検証し、float のリストの組に変換して返す" },
#   "処理": [
#     "両方の数列を float のリストに変換する",
#     "長さが同じであることを確認する",
#     "要素数が2以上であることを確認する",
#     "全要素が NaN・無限大でないことを確認する",
#     "どちらの列も分散が0でないことを確認する"
#   ],
#   "引数": { "x": "一つ目の数列", "y": "二つ目の数列" },
#   "戻り値": { "xs": "検証済みの一つ目の float リスト", "ys": "検証済みの二つ目の float リスト" },
#   "エラー": { "ValueError": "長さが違う、2未満、NaN・無限大を含む、分散が0のいずれか" }
# }
def _validate_pair(x, y):
    # 数列を float のリストに変換する
    xs = [float(v) for v in x]
    ys = [float(v) for v in y]

    # 長さが違うと対応する組を作れない
    if len(xs) != len(ys):
        raise ValueError("二つの数列の長さが違います")
    # 2未満では相関を求める意味がない
    if len(xs) < 2:
        raise ValueError("要素数は2以上にしてください")
    # NaN と無限大は順位を決められない
    for v in xs + ys:
        if not math.isfinite(v):
            raise ValueError("NaN または無限大は扱えません")
    # 全要素が同じ列は分散が0になり、相関係数の分母が0になる
    if _is_constant(xs) or _is_constant(ys):
        raise ValueError("全要素が同じ数列は相関係数を求められません")

    return xs, ys


# {
#   "責務": { "_is_constant": "列の全要素が同じ値かどうかを判定する" },
#   "処理": ["先頭の要素と全要素を比べる"],
#   "引数": { "values": "判定する float のリスト（空でないこと）" },
#   "戻り値": { "is_constant": "全要素が同じなら True、そうでなければ False" }
# }
def _is_constant(values):
    # 先頭の値と違うものが一つでもあれば定数ではない
    first = values[0]
    return all(v == first for v in values)


# {
#   "責務": { "_average_ranks": "値の列を平均順位（同順位は平均）に変換する" },
#   "処理": [
#     "値の昇順に元の添字を並べる",
#     "同じ値が続く区間を見つける",
#     "区間の順位（1始まり）の平均を全員に割り当てる"
#   ],
#   "引数": { "values": "順位に変換する float のリスト" },
#   "戻り値": { "ranks": "元の並びと同じ順の平均順位のリスト" },
#   "補足": ["同順位は平均順位になる。例えば 1 位と 2 位が同値なら両方 1.5"]
# }
def _average_ranks(values):
    n = len(values)
    # 値の小さい順に元の添字を並べる
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n

    i = 0
    while i < n:
        # 同じ値が続く区間の終わりを探す
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        # 区間の順位は i+1 から j+1 までなので、その平均を使う
        average_rank = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = average_rank
        i = j + 1

    return ranks


# {
#   "責務": { "_pearson": "二つの数列のピアソンの積率相関係数を求める" },
#   "処理": [
#     "両方の平均を求める",
#     "偏差の積の和と偏差の二乗和を求める",
#     "相関係数を求める"
#   ],
#   "引数": { "xs": "一つ目の float リスト", "ys": "二つ目の float リスト（xs と同じ長さ）" },
#   "戻り値": { "r": "ピアソンの相関係数（-1 以上 1 以下）" },
#   "補足": ["分散が0の列を渡さないこと（呼び出し側の検証に任せる）"]
# }
def _pearson(xs, ys):
    n = len(xs)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n

    # 偏差の積の和と、それぞれの偏差の二乗和
    sxy = 0.0
    sxx = 0.0
    syy = 0.0
    for a, b in zip(xs, ys):
        dx = a - mean_x
        dy = b - mean_y
        sxy += dx * dy
        sxx += dx * dx
        syy += dy * dy

    return sxy / math.sqrt(sxx * syy)


# {
#   "責務": { "spearman": "二つの数列のスピアマンの順位相関係数を求める" },
#   "処理": [
#     "数列を検証して float に変換する",
#     "それぞれの列を平均順位に変換する",
#     "平均順位どうしのピアソンの相関係数を求める",
#     "丸め誤差で ±1 を超えた値を範囲内に収める"
#   ],
#   "引数": {
#     "x": "一つ目の数列（数値の反復可能オブジェクト）",
#     "y": "二つ目の数列（x と同じ長さ）"
#   },
#   "戻り値": { "rho": "スピアマンの順位相関係数（-1 以上 1 以下の float）" },
#   "エラー": {
#     "ValueError": "長さが違う、2未満、NaN・無限大を含む、分散が0のいずれか"
#   },
#   "補足": [
#     "同順位は平均順位にして扱う",
#     "順位だけを使うので、単調な関係があれば値が大きくても1に近づく"
#   ]
# }
def spearman(x, y):
    # 入力を検証して float のリストにする
    xs, ys = _validate_pair(x, y)

    # 同順位を平均順位にしてからピアソンの相関を求める
    rho = _pearson(_average_ranks(xs), _average_ranks(ys))

    # 丸め誤差で 1.0000000000000002 のような値が出ることがあるため範囲内に収める
    return max(-1.0, min(1.0, rho))


# {
#   "責務": { "kendall_tau_b": "二つの数列のケンドールの τ-b を求める（同順位を補正）" },
#   "処理": [
#     "数列を検証して float に変換する",
#     "全ての組（i < j）について、x と y の大小関係を比べる",
#     "一致・不一致の組数と、x だけ・y だけの同順位の組数を数える",
#     "(一致 − 不一致) を sqrt((n0 − x の同順位) × (n0 − y の同順位)) で割る"
#   ],
#   "引数": {
#     "x": "一つ目の数列（数値の反復可能オブジェクト）",
#     "y": "二つ目の数列（x と同じ長さ）"
#   },
#   "戻り値": { "tau_b": "ケンドールの τ-b（-1 以上 1 以下の float）" },
#   "エラー": {
#     "ValueError": "長さが違う、2未満、NaN・無限大を含む、分散が0のいずれか"
#   },
#   "補足": [
#     "n0 は要素数の組の総数 n(n-1)/2 である",
#     "x と y の両方で同順位の組は、同順位の数の両方に数える",
#     "計算量は O(n^2) である"
#   ]
# }
def kendall_tau_b(x, y):
    # 入力を検証して float のリストにする
    xs, ys = _validate_pair(x, y)
    n = len(xs)

    concordant = 0  # 一致の組
    discordant = 0  # 不一致の組
    tie_x = 0       # x だけが同順位の組（両方同順位の組を含む）
    tie_y = 0       # y だけが同順位の組（両方同順位の組を含む）

    for i in range(n):
        for j in range(i + 1, n):
            # 大小関係を -1 / 0 / 1 で表す
            sx = (xs[i] > xs[j]) - (xs[i] < xs[j])
            sy = (ys[i] > ys[j]) - (ys[i] < ys[j])

            if sx == 0:
                tie_x += 1
            if sy == 0:
                tie_y += 1
            if sx == 0 or sy == 0:
                continue
            if sx == sy:
                concordant += 1
            else:
                discordant += 1

    # 全組の数
    n0 = n * (n - 1) // 2
    denominator = math.sqrt((n0 - tie_x) * (n0 - tie_y))

    return (concordant - discordant) / denominator
