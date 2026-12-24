"""Pearson のカイ二乗検定による分割表の独立性検定。

外部の数値ライブラリは使わず、標準ライブラリの math のみで計算する。
"""

import math

# 連分数・級数の打ち切り判定に使う相対誤差の許容値
_EPS = 1e-14
# 連分数の除算で 0 に近づく時の下限値（ゼロ除算の回避用）
_FPMIN = 1e-300
# 級数・連分数の最大反復回数
_MAX_ITER = 10000


# {
#   "責務": {"_check_count": "分割表の1要素が非負整数であることを検証する"},
#   "処理": ["bool と int 以外を TypeError にする", "負の値を ValueError にする"],
#   "引数": {"value": "検査する要素の値", "row": "要素の行番号", "col": "要素の列番号"},
#   "戻り値": [],
#   "エラー": {"TypeError": "bool または int 以外の値", "ValueError": "負の値"}
# }
def _check_count(value, row, col):
    # bool は int の派生型だが、度数としては扱わないので除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"table[{row}][{col}] は整数である必要があります")
    if value < 0:
        raise ValueError(f"table[{row}][{col}] は非負である必要があります")


# {
#   "責務": {"_validate_table": "分割表の形と要素を検証し、行数と列数を返す"},
#   "処理": [
#     "table が list または tuple かを確認する",
#     "行数が 2 以上かを確認する",
#     "各行が list または tuple で、列数が同じかを確認する",
#     "列数が 2 以上かを確認する",
#     "各要素を _check_count で検証する"
#   ],
#   "引数": {"table": "同じ長さの非負整数の行の列"},
#   "戻り値": [{"rows": "行数", "cols": "列数"}],
#   "エラー": {
#     "TypeError": "table・行・要素の型が不正",
#     "ValueError": "行数・列数が 2 未満、行の長さが不揃い、要素が負"
#   }
# }
def _validate_table(table):
    # 外側は list か tuple のみ受け付ける（文字列などは行の列とみなさない）
    if not isinstance(table, (list, tuple)):
        raise TypeError("table は list または tuple である必要があります")
    rows = len(table)
    if rows < 2:
        raise ValueError("分割表は 2 行以上必要です")
    # 1行目から列数を決める
    if not isinstance(table[0], (list, tuple)):
        raise TypeError("table の各行は list または tuple である必要があります")
    cols = len(table[0])
    if cols < 2:
        raise ValueError("分割表は 2 列以上必要です")
    for r, row in enumerate(table):
        if not isinstance(row, (list, tuple)):
            raise TypeError("table の各行は list または tuple である必要があります")
        if len(row) != cols:
            raise ValueError("分割表の各行は同じ長さである必要があります")
        for c, value in enumerate(row):
            _check_count(value, r, c)
    return rows, cols


# {
#   "責務": {"_gamma_series": "正則化された下側不完全ガンマ関数 P(a, x) を級数展開で求める"},
#   "処理": [
#     "前因子 exp(-x + a ln x - ln Γ(a)) を計算する",
#     "級数 Σ x^n / (a(a+1)...(a+n)) を項が十分小さくなるまで加える",
#     "前因子と級数の積を返す"
#   ],
#   "引数": {"a": "形状パラメータ（正の値）", "x": "積分の上限（非負の値）"},
#   "戻り値": [{"p": "P(a, x) の値（0 以上 1 以下の近似値）"}],
#   "エラー": {},
#   "補足": ["x < a + 1 の領域で使うと収束が速い", "x が 0 の場合は呼び出し側で扱う"]
# }
def _gamma_series(a, x):
    # ガンマ関数の対数を使い、大きな値でのオーバーフローを避ける
    prefactor = math.exp(-x + a * math.log(x) - math.lgamma(a))
    # 級数の初項 1/a
    term = 1.0 / a
    total = term
    ap = a
    for _ in range(_MAX_ITER):
        ap += 1.0
        term *= x / ap
        total += term
        # 項が和に対して十分小さくなったら打ち切る
        if abs(term) < abs(total) * _EPS:
            break
    return prefactor * total


# {
#   "責務": {"_gamma_continued_fraction": "正則化された上側不完全ガンマ関数 Q(a, x) を連分数で求める"},
#   "処理": [
#     "Lentz 法の初期値を設定する",
#     "連分数の各項を順に更新する",
#     "更新量が 1 に十分近づいたら打ち切る",
#     "前因子と連分数の値の積を返す"
#   ],
#   "引数": {"a": "形状パラメータ（正の値）", "x": "積分の下限（x ≥ a + 1 を想定）"},
#   "戻り値": [{"q": "Q(a, x) の値（0 以上 1 以下の近似値）"}],
#   "エラー": {},
#   "補足": ["x ≥ a + 1 の領域で使うと収束が速い", "最大反復回数に達しても、その時点の値を返す"]
# }
def _gamma_continued_fraction(a, x):
    # 前因子は級数と同じ式を使う
    prefactor = math.exp(-x + a * math.log(x) - math.lgamma(a))
    # Lentz 法の初期化
    b = x + 1.0 - a
    c = 1.0 / _FPMIN
    d = 1.0 / b
    h = d
    for i in range(1, _MAX_ITER + 1):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = b + an / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        # 更新量が 1 に十分近ければ収束とみなす
        if abs(delta - 1.0) < _EPS:
            break
    return prefactor * h


# {
#   "責務": {"_upper_regularized_gamma": "正則化された上側不完全ガンマ関数 Q(a, x) を数値計算する"},
#   "処理": [
#     "引数を検証する",
#     "x が 0 なら 1 を返す",
#     "x < a + 1 なら級数で P(a, x) を求め、1 から引いて Q を得る",
#     "それ以外は連分数で Q(a, x) を直接求める",
#     "結果を 0 以上 1 以下に収める"
#   ],
#   "引数": {"a": "形状パラメータ（正の値）", "x": "積分の下限（非負の値）"},
#   "戻り値": [{"q": "上側確率 Q(a, x)"}],
#   "エラー": {"ValueError": "a が 0 以下、または x が負"},
#   "補足": ["カイ二乗分布の上側確率は Q(df/2, χ²/2) で得られる"]
# }
def _upper_regularized_gamma(a, x):
    if a <= 0:
        raise ValueError("a は正の値である必要があります")
    if x < 0:
        raise ValueError("x は非負の値である必要があります")
    # x = 0 では積分の範囲が空なので、上側確率は 1
    if x == 0:
        return 1.0
    if x < a + 1.0:
        q = 1.0 - _gamma_series(a, x)
    else:
        q = _gamma_continued_fraction(a, x)
    # 数値誤差で範囲外に出た場合に備えて収める
    return min(1.0, max(0.0, q))


# {
#   "責務": {"chi2_independence": "分割表の Pearson のカイ二乗検定で独立性を調べ、統計量・自由度・p 値を返す"},
#   "処理": [
#     "分割表の形と要素を検証する",
#     "行和・列和・総数を求め、周辺度数に 0 がないか確認する",
#     "各セルの期待度数 E = 行和 × 列和 / 総数 を求める",
#     "統計量 χ² = Σ(O − E)² / E を求める",
#     "自由度 (r − 1)(c − 1) を求める",
#     "p 値を Q(df/2, χ²/2) で求める"
#   ],
#   "引数": {"table": "同じ長さの非負整数の行の列（2 行 2 列以上）"},
#   "戻り値": [
#     {"statistic": "χ² 統計量（float）"},
#     {"df": "自由度（int）"},
#     {"p_value": "上側確率 p 値（float）"}
#   ],
#   "エラー": {
#     "TypeError": "table・行・要素の型が不正、または bool・非整数の要素",
#     "ValueError": "行数・列数が 2 未満、行の長さが不揃い、負の要素、周辺度数に 0 がある"
#   },
#   "補足": [
#     "p 値は外部ライブラリを使わず、正則化された不完全ガンマ関数で計算する",
#     "期待度数が小さい場合、カイ二乗近似の精度は低下する"
#   ]
# }
def chi2_independence(table):
    rows, cols = _validate_table(table)

    # 行和・列和・総数を求める
    row_sums = [sum(table[r]) for r in range(rows)]
    col_sums = [sum(table[r][c] for r in range(rows)) for c in range(cols)]
    total = sum(row_sums)

    # 周辺度数に 0 があると期待度数が 0 になり、統計量が定義できない
    if any(s == 0 for s in row_sums) or any(s == 0 for s in col_sums):
        raise ValueError("周辺度数に 0 がある分割表は検定できません")

    # 期待度数との差の二乗を期待度数で割って合計する
    statistic = 0.0
    for r in range(rows):
        for c in range(cols):
            expected = row_sums[r] * col_sums[c] / total
            diff = table[r][c] - expected
            statistic += diff * diff / expected

    # 自由度は (行数 − 1)(列数 − 1)
    df = (rows - 1) * (cols - 1)

    # カイ二乗分布の上側確率は Q(df/2, χ²/2)
    p_value = _upper_regularized_gamma(df / 2.0, statistic / 2.0)

    return float(statistic), int(df), float(p_value)
