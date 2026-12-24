"""対応のある二標本の差に対する Wilcoxon の符号順位検定（正規近似）を行うモジュールです。"""

import math


# {
#   "責務": {"_to_float_list": "入力の列を実数のリストに変換し、型と値を検証する"},
#   "処理": [
#     "入力を列として読み出す",
#     "各要素が bool でない int または float であることを確かめる",
#     "各要素を float にして有限値であることを確かめる"
#   ],
#   "引数": {
#     "values": "実数の列（list, tuple など反復可能なもの）",
#     "name": "エラーメッセージに使う引数名（x または y）"
#   },
#   "戻り値": ["float の値のリスト"],
#   "エラー": {
#     "TypeError": "列でない、または要素が数値でない・bool である",
#     "ValueError": "要素が nan や inf などの有限でない値である"
#   },
#   "補足": ["内部用の関数で、公開しない"]
# }
def _to_float_list(values, name):
    # 列として読み出せない値は型エラーにする
    try:
        items = list(values)
    except TypeError:
        raise TypeError(f"{name} は列である必要があります")

    result = []
    for v in items:
        # bool は int の部分型だが、数値として扱わない
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError(f"{name} の要素は int または float である必要があります")
        f = float(v)
        # 順位付けを壊す nan や inf は受け付けない
        if not math.isfinite(f):
            raise ValueError(f"{name} に有限でない値（nan・inf）は使えません")
        result.append(f)
    return result


# {
#   "責務": {"_phi": "標準正規分布の累積分布関数 Φ(z) を math.erf で求める"},
#   "処理": ["Φ(z) = (1 + erf(z / √2)) / 2 を計算する"],
#   "引数": {"z": "標準正規分布上の値"},
#   "戻り値": ["Φ(z) の値（0 以上 1 以下）"],
#   "補足": ["内部用の関数で、公開しない"]
# }
def _phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


# {
#   "責務": {
#     "wilcoxon_signed_rank": "対応する二標本の差の符号と大きさの順位から、中央値の差が 0 かを正規近似で検定する"
#   },
#   "処理": [
#     "x と y を検証して実数のリストにする",
#     "長さが同じか確かめる",
#     "差 d = x - y を求め、0 の組を除く",
#     "残った組が無ければエラーにする",
#     "|d| の順位を付け、同順位は平均順位にする",
#     "正の差の順位和 W+ と負の差の順位和 W- を求め、W = min(W+, W-) とする",
#     "非零の組数 n から平均 n(n+1)/4 と分散を求め、同順位の補正 Σ(t³−t)/48 を引く",
#     "連続性補正 0.5 を入れた z を求める",
#     "両側の p 値 2(1−Φ(|z|)) を求める"
#   ],
#   "引数": {
#     "x": "対応する測定値の列（y と同じ長さ）",
#     "y": "対応する測定値の列（x と同じ長さ）"
#   },
#   "戻り値": {
#     "W": "検定統計量 min(W+, W-)（float）",
#     "p値": "両側の正規近似 p 値（float）"
#   },
#   "エラー": {
#     "ValueError": "x と y の長さが違う、差が全部 0 である、または nan・inf を含む",
#     "TypeError": "列でない、要素が数値でない、または bool である"
#   },
#   "補足": [
#     "正規近似のため、標本が小さい場合は厳密な分布と p 値が異なる",
#     "外部ライブラリには依存せず、標準ライブラリの math のみを使う"
#   ]
# }
def wilcoxon_signed_rank(x, y):
    # 入力を検証して実数のリストにする
    xs = _to_float_list(x, "x")
    ys = _to_float_list(y, "y")
    if len(xs) != len(ys):
        raise ValueError("x と y の長さが違います")

    # 差を求め、差が 0 の組は除く
    diffs = [a - b for a, b in zip(xs, ys) if a - b != 0.0]
    n = len(diffs)
    if n == 0:
        raise ValueError("差が 0 の組を除くと 1 組も残りません")

    # 絶対値の小さい順に並べた添字
    order = sorted(range(n), key=lambda i: abs(diffs[i]))

    # 同順位は平均順位にし、同順位の群の大きさを記録する
    ranks = [0.0] * n
    tie_groups = []
    i = 0
    while i < n:
        # 同じ |d| が続く範囲 i..j を探す
        j = i
        while j + 1 < n and abs(diffs[order[j + 1]]) == abs(diffs[order[i]]):
            j += 1
        # 順位は 1 始まりなので、範囲の平均順位は (i+1 + j+1) / 2
        avg_rank = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        t = j - i + 1
        if t > 1:
            tie_groups.append(t)
        i = j + 1

    # 正の差の順位和と負の差の順位和から検定統計量 W を求める
    w_plus = sum(r for r, d in zip(ranks, diffs) if d > 0)
    w_minus = sum(r for r, d in zip(ranks, diffs) if d < 0)
    w = min(w_plus, w_minus)

    # 平均と、同順位の補正を入れた分散
    mean = n * (n + 1) / 4.0
    tie_correction = sum(t ** 3 - t for t in tie_groups) / 48.0
    variance = n * (n + 1) * (2 * n + 1) / 24.0 - tie_correction

    # 連続性補正 0.5 を入れた z（W は平均以下なので、補正で 0 に近づける）
    z = (w - mean + 0.5) / math.sqrt(variance)

    # 両側 p 値を求め、誤差で 0 から 1 の外に出た場合は丸める
    p = 2.0 * (1.0 - _phi(abs(z)))
    p = min(1.0, max(0.0, p))
    return (float(w), float(p))
