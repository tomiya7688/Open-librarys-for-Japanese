"""非負値行列因子分解（NMF）を乗法更新則で求める（標準ライブラリの math と random のみ）。

Lee と Seung（2001）の乗法更新則で、Frobenius ノルムの二乗を減らす。行列は list の list で与える。
"""

import math
import random

# 分母が 0 になるのを防ぐ小さな値
_EPS = 1e-12

# 初期値の下限（0 のままだと乗法更新で値が 0 から動かないため、正の値から始める）
_INIT_LOW = 0.1
_INIT_HIGH = 1.0


# {
#   "責務": {"_check_matrix": "行列が矩形で、全要素が有限の数であることを確かめ、float の行列に直す"},
#   "処理": [
#     "list か tuple の行でなければ TypeError を送出する",
#     "空の行列、または行の長さが揃っていなければ ValueError を送出する",
#     "各要素が bool・数値以外なら TypeError、NaN・無限大なら ValueError を送出する",
#     "float に直した行列を新しい list として返す"
#   ],
#   "引数": {
#     "matrix": "検査する行列（行の list か tuple）",
#     "allow_negative": "負の値を許すか（再構成の検査では許し、分解の入力では許さない）"
#   },
#   "戻り値": {"rows": "float の要素からなる新しい行列（list の list）"},
#   "エラー": {
#     "TypeError": "行列・行が list か tuple でない、または要素が数値でない（bool を含む）",
#     "ValueError": "空、行の長さが揃っていない、NaN・無限大、または負の値（許さない場合）"
#   },
#   "補足": ["負の値の拒否は呼び出し側が allow_negative で決める"]
# }
def _check_matrix(matrix, allow_negative=False):
    if not isinstance(matrix, (list, tuple)):
        raise TypeError("行列は行の list か tuple である必要があります")
    if len(matrix) == 0:
        raise ValueError("行列は 1 行以上必要です")

    rows = []
    width = None
    for row in matrix:
        if not isinstance(row, (list, tuple)):
            raise TypeError("行列の各行は list か tuple である必要があります")
        if width is None:
            width = len(row)
            if width == 0:
                raise ValueError("行列は 1 列以上必要です")
        elif len(row) != width:
            raise ValueError("行列の各行の長さは揃っている必要があります")

        new_row = []
        for value in row:
            # bool は int の部分類だが、フラグを行列の要素として渡した誤りを防ぐため拒否する
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("行列の要素は数値である必要があります")
            if math.isnan(value) or math.isinf(value):
                raise ValueError("行列の要素は有限の数である必要があります")
            if value < 0 and not allow_negative:
                raise ValueError("行列の要素は 0 以上である必要があります")
            new_row.append(float(value))
        rows.append(new_row)
    return rows


# {
#   "責務": {"_check_int": "整数の引数が bool でなく int であることを確かめる"},
#   "処理": [
#     "bool または int 以外なら TypeError を送出する",
#     "値が下限より小さければ ValueError を送出する"
#   ],
#   "引数": {
#     "value": "検査する整数",
#     "name": "エラーメッセージに使う表示名",
#     "minimum": "許す最小値"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "下限より小さい"
#   },
#   "補足": ["上限（行列の次元など）は呼び出し側で検査する"]
# }
def _check_int(value, name, minimum) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は int である必要があります")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上である必要があります")


# {
#   "責務": {"_multiply": "2 つの行列の積を求める（標準ライブラリだけで書く）"},
#   "処理": [
#     "左の行列の列数と右の行列の行数が等しいことを前提に、内積を要素ごとに求める",
#     "結果の行列を新しい list の list として返す"
#   ],
#   "引数": {
#     "left": "左の行列（m × p）",
#     "right": "右の行列（p × n）"
#   },
#   "戻り値": {"product": "積の行列（m × n）"},
#   "エラー": {},
#   "補足": ["次元の検査は呼び出し側が行う"]
# }
def _multiply(left, right):
    # 右の行列の列を先に取り出し、内積を計算しやすくする
    columns = list(zip(*right))
    return [[sum(a * b for a, b in zip(row, col)) for col in columns] for row in left]


# {
#   "責務": {"_transpose": "行列の行と列を入れ替える"},
#   "処理": ["行と列の添字を入れ替えた新しい行列を作る"],
#   "引数": {"matrix": "入れ替える行列"},
#   "戻り値": {"result": "転置した行列（list の list）"},
#   "エラー": {},
#   "補足": []
# }
def _transpose(matrix):
    return [list(col) for col in zip(*matrix)]


# {
#   "責務": {"_initial_matrix": "seed に従って正の乱数の行列を作る"},
#   "処理": [
#     "seed で乱数生成器を作り、同じ seed なら同じ値になるようにする",
#     "指定の行数と列数の行列を、下限と上限の間の一様乱数で埋める"
#   ],
#   "引数": {
#     "rows": "行数",
#     "cols": "列数",
#     "rng": "乱数生成器（random.Random）"
#   },
#   "戻り値": {"matrix": "初期値の行列（list の list）"},
#   "エラー": {},
#   "補足": ["乱数生成器を引数で受け取るので、W と H を同じ系列から続けて作れる"]
# }
def _initial_matrix(rows, cols, rng):
    return [[rng.uniform(_INIT_LOW, _INIT_HIGH) for _ in range(cols)] for _ in range(rows)]


# {
#   "責務": {"nmf_factorize": "非負の行列 V を、非負の基底 W と係数 H の積 V ≈ W H に分解する"},
#   "処理": [
#     "行列と成分数・反復回数・seed を検査する",
#     "seed から正の乱数で W と H を初期化する",
#     "反復ごとに H を更新し、続けて W を更新する（乗法更新則）",
#     "W と H を返す"
#   ],
#   "引数": {
#     "matrix": "分解する非負の行列 V（m × n の list の list）",
#     "components": "成分数 k（1 以上で、min(m, n) 以下）",
#     "max_iter": "乗法更新の反復回数（1 以上）",
#     "seed": "初期値の乱数の seed（int）"
#   },
#   "戻り値": {
#     "W": "基底行列（m × k）",
#     "H": "係数行列（k × n）"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）、または要素が数値でない",
#     "ValueError": "行列が不正、負の値を含む、成分数が範囲外、または反復回数が 0 以下"
#   },
#   "補足": [
#     "同じ入力と seed なら、結果は毎回同じになる",
#     "分母に小さな値を足すので、ゼロ除算は起きない",
#     "反復を増やすと、Frobenius 誤差は単調に減る（乗法更新則の性質）"
#   ]
# }
def nmf_factorize(matrix, components, max_iter=200, seed=0):
    # 引数の型と値を先に確かめる
    V = _check_matrix(matrix)
    _check_int(components, "components", 1)
    _check_int(max_iter, "max_iter", 1)
    _check_int(seed, "seed", -(2 ** 63))

    m = len(V)
    n = len(V[0])
    if components > min(m, n):
        raise ValueError("components は行列の次元 min(m, n) 以下である必要があります")

    # 同じ seed で同じ初期値になるように乱数生成器を作る
    rng = random.Random(seed)
    W = _initial_matrix(m, components, rng)
    H = _initial_matrix(components, n, rng)

    for _ in range(max_iter):
        # H の更新： H ← H * (Wᵀ V) / (Wᵀ W H)
        Wt = _transpose(W)
        numer_h = _multiply(Wt, V)
        denom_h = _multiply(_multiply(Wt, W), H)
        H = [[H[i][j] * numer_h[i][j] / (denom_h[i][j] + _EPS) for j in range(n)] for i in range(components)]

        # W の更新： W ← W * (V Hᵀ) / (W H Hᵀ)（更新後の H を使う）
        Ht = _transpose(H)
        numer_w = _multiply(V, Ht)
        denom_w = _multiply(W, _multiply(H, Ht))
        W = [[W[i][j] * numer_w[i][j] / (denom_w[i][j] + _EPS) for j in range(components)] for i in range(m)]
    return W, H


# {
#   "責務": {"nmf_error": "分解の結果 W H が元の行列 V をどれだけ再構成できているかを、Frobenius 誤差で返す"},
#   "処理": [
#     "行列 V・W・H の形（V は m × n、W は m × k、H は k × n）を検査する",
#     "W と H の積を求め、V との差の要素の二乗和の平方根を計算する"
#   ],
#   "引数": {
#     "matrix": "元の行列 V（m × n）",
#     "W": "基底行列（m × k）",
#     "H": "係数行列（k × n）"
#   },
#   "戻り値": {"error": "||V - W H||_F（Frobenius ノルム、0 以上）"},
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）、または要素が数値でない",
#     "ValueError": "行列が不正、NaN・無限大を含む、または W と H の形が V と合わない"
#   },
#   "補足": ["W と H は負の値を許す（誤差の計算だけに使うため）"]
# }
def nmf_error(matrix, W, H):
    V = _check_matrix(matrix)
    W_rows = _check_matrix(W, allow_negative=True)
    H_rows = _check_matrix(H, allow_negative=True)

    m = len(V)
    n = len(V[0])
    k = len(W_rows[0])
    if len(W_rows) != m or len(H_rows) != k or len(H_rows[0]) != n:
        raise ValueError("W と H の形が行列 V と合いません（W は m × k、H は k × n）")

    # 再構成 W H と V の差の二乗和を求める
    approx = _multiply(W_rows, H_rows)
    total = 0.0
    for i in range(m):
        for j in range(n):
            diff = V[i][j] - approx[i][j]
            total += diff * diff
    return math.sqrt(total)
