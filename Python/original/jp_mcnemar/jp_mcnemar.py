import math


# {
#   "責務": { "mcnemar_test": "対応のある二値データについてMcNemar検定の統計量とp値を求める" },
#   "処理": [
#     "二つの列の型・長さ・空でないことを検証する",
#     "片方だけ正解の数 b と、その逆の数 c を数える",
#     "不一致の合計が0なら統計量0.0とp値1.0を返す",
#     "連続性補正を適用したカイ二乗統計量を計算する",
#     "誤差関数でp値（自由度1の上側確率）を計算する"
#   ],
#   "引数": {
#     "a_correct": "一つ目の手法の正解判定の列（bool のみ、1件以上）",
#     "b_correct": "二つ目の手法の正解判定の列（bool のみ、a_correct と同じ長さ）",
#     "continuity": "True なら連続性補正（補正量1）を適用する。False なら補正しない"
#   },
#   "戻り値": [
#     "統計量（float）",
#     "p値（float、自由度1のカイ二乗分布の上側確率）"
#   ],
#   "エラー": {
#     "ValueError": "二つの列の長さが違う、または空である",
#     "TypeError": "列の要素が bool 以外である、または continuity が bool でない"
#   },
#   "補足": [
#     "b は a_correct が True かつ b_correct が False の件数、c はその逆の件数である",
#     "統計量は (|b - c| - 補正)^2 / (b + c) で、補正は continuity が True なら1、False なら0",
#     "b + c が0なら統計量は0.0、p値は1.0である",
#     "p値は erfc(sqrt(統計量 / 2)) で求める（外部ライブラリは使わない）"
#   ]
# }
def mcnemar_test(a_correct, b_correct, continuity):
    # 列を一度だけ読み込む（反復可能なオブジェクトを受け取るため）
    a_list = list(a_correct)
    b_list = list(b_correct)

    # 型の検証: 連続性補正は bool のみ受け付ける
    if not isinstance(continuity, bool):
        raise TypeError("continuity は bool でなければなりません")

    # 長さと空の検証
    if len(a_list) != len(b_list):
        raise ValueError("a_correct と b_correct の長さが一致しません")
    if len(a_list) == 0:
        raise ValueError("列が空です")

    # 要素の型検証（bool 以外は拒否する）
    for value in a_list + b_list:
        if not isinstance(value, bool):
            raise TypeError("列の要素は bool でなければなりません")

    # b: a が正解で b が不正解の件数
    b = 0
    # c: a が不正解で b が正解の件数
    c = 0
    for a_value, b_value in zip(a_list, b_list):
        if a_value and not b_value:
            b += 1
        elif (not a_value) and b_value:
            c += 1

    # 不一致が無い場合は検定できないため、統計量0.0とp値1.0を返す
    if b + c == 0:
        return 0.0, 1.0

    # 連続性補正量（True なら1、False なら0）
    correction = 1 if continuity else 0

    # 連続性補正を適用したカイ二乗統計量
    statistic = (abs(b - c) - correction) ** 2 / (b + c)

    # 自由度1のカイ二乗分布の上側確率を誤差関数で求める
    p_value = math.erfc(math.sqrt(statistic / 2))

    return float(statistic), float(p_value)
