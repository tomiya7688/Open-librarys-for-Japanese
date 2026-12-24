# 2 行 2 列の分割表に対する Fisher の正確検定（両側）を行うモジュール。標準ライブラリのみを使う。
import math
from fractions import Fraction


# {
#   "責務": {"_validate_table": "分割表の外形・要素の型・値の範囲を検査し、整数の 2x2 に正規化する"},
#   "処理": [
#     "外側と各行が list か tuple であることを確かめる",
#     "行数と列数がそれぞれ 2 であることを確かめる",
#     "各要素が bool でない int であることを確かめる",
#     "各要素が非負であることを確かめる",
#     "((a, b), (c, d)) の形で返す"
#   ],
#   "引数": {"table": "2 行 2 列の非負整数の表（list または tuple のネスト）"},
#   "戻り値": {"normalized": "要素を int に揃えた ((a, b), (c, d)) の形の tuple"},
#   "エラー": {
#     "TypeError": "table または行が list・tuple でない、または要素が int でない、または bool である",
#     "ValueError": "行数または列数が 2 でない、または要素が負である"
#   },
#   "補足": ["形の検査は要素の型検査より先に行う"]
# }
def _validate_table(table):
    # 外側が list か tuple であることを確かめる
    if not isinstance(table, (list, tuple)):
        raise TypeError("table は list か tuple である必要があります")
    # 行数が 2 であることを確かめる
    if len(table) != 2:
        raise ValueError("table は 2 行である必要があります")
    # 各行が list か tuple で、2 列であることを確かめる
    for row in table:
        if not isinstance(row, (list, tuple)):
            raise TypeError("各行は list か tuple である必要があります")
        if len(row) != 2:
            raise ValueError("各行は 2 列である必要があります")
    # 要素の型と値を検査する（bool は int の下位型なので先に除外する）
    for row in table:
        for value in row:
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError("要素は整数である必要があります")
            if value < 0:
                raise ValueError("要素は非負である必要があります")
    # 検査済みの値を int のまま 2x2 の形で返す
    (a, b), (c, d) = table
    return ((int(a), int(b)), (int(c), int(d)))


# {
#   "責務": {"fisher_exact": "2x2 の分割表から、オッズ比と両側 Fisher 正確検定の p 値を返す"},
#   "処理": [
#     "_validate_table で表を検査し、a, b, c, d を取り出す",
#     "行の周辺度数 r1, r2 と列の周辺度数 c1, c2 と総数 n を求める",
#     "周辺度数に 0 があれば ValueError にする",
#     "オッズ比を求める（b または c が 0 なら、a·d が 0 のとき nan、それ以外は inf）",
#     "超幾何分布の確率 P(X=k) = C(r1,k)C(r2,c1-k)/C(n,c1) を Fraction で k ごとに求める",
#     "観測表の確率以下の確率を Fraction で比較して足し、両側 p 値とする",
#     "オッズ比と p 値を float にして返す"
#   ],
#   "引数": {"table": "2 行 2 列の非負整数の表。[[a, b], [c, d]] の形"},
#   "戻り値": {
#     "odds_ratio": "オッズ比 (a·d)/(b·c) の float。b または c が 0 のとき inf（a·d も 0 なら nan）",
#     "p_value": "両側 Fisher 正確検定の p 値の float（0 以上 1 以下）"
#   },
#   "エラー": {
#     "TypeError": "table の形や要素の型が不正、または要素が bool",
#     "ValueError": "行数・列数が 2 でない、要素が負、または周辺度数に 0 がある"
#   },
#   "補足": [
#     "確率の比較は Fraction で行い、丸め誤差で同じ確率の判定が揺れないようにする",
#     "a·d も 0 のときのオッズ比 nan は、周辺度数 0 の検査により到達しない防御的な分岐である"
#   ]
# }
def fisher_exact(table):
    # 表を検査して a, b, c, d を取り出す
    (a, b), (c, d) = _validate_table(table)
    # 行と列の周辺度数と総数を求める
    r1 = a + b
    r2 = c + d
    c1 = a + c
    c2 = b + d
    n = r1 + r2
    # 周辺度数に 0 があると、オッズ比と p 値が定義できない
    if 0 in (r1, r2, c1, c2):
        raise ValueError("周辺度数に 0 があるため計算できません")
    # オッズ比を求める。分母が 0 のときは float の無限大か nan にする
    if b == 0 or c == 0:
        if a * d == 0:
            odds_ratio = float("nan")
        else:
            odds_ratio = float("inf")
    else:
        odds_ratio = float(Fraction(a * d, b * c))
    # 超幾何分布の全体の分母 C(n, c1) を求める
    total = math.comb(n, c1)
    # 観測表の確率を Fraction で求める
    observed = Fraction(math.comb(r1, a) * math.comb(r2, c1 - a), total)
    # 取り得る a の値の範囲は、max(0, c1-r2) 以上 min(r1, c1) 以下
    low = max(0, c1 - r2)
    high = min(r1, c1)
    # 観測確率以下の確率を足し合わせ、両側 p 値とする
    p_value = Fraction(0)
    for k in range(low, high + 1):
        prob = Fraction(math.comb(r1, k) * math.comb(r2, c1 - k), total)
        if prob <= observed:
            p_value += prob
    # 戻り値は float にして返す
    return (odds_ratio, float(p_value))
