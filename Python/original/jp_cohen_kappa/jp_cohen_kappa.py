from collections import Counter


# {
#   "責務": { "cohen_kappa": "二人の評定者のラベル列からコーエンの κ を求める" },
#   "処理": [
#     "二つの列を list に変換し、長さが同じで 1 以上か検証する",
#     "完全一致の数を数える",
#     "各ラベルの出現数の積の和（偶然の一致の数）を求める",
#     "分母 n² − 偶然の一致の数 が 0 なら ValueError を送出する",
#     "(一致数 × n − 偶然の一致の数) / (n² − 偶然の一致の数) を float で返す"
#   ],
#   "引数": {
#     "a": "一人目の評定者のラベル列（反復可能）",
#     "b": "二人目の評定者のラベル列（反復可能。a と同じ長さ）"
#   },
#   "戻り値": { "kappa": "コーエンの κ（float）。完全一致で 1.0" },
#   "エラー": {
#     "ValueError": "二つの列の長さが違う、または空の場合",
#     "ValueError (分母0)": "偶然の一致の割合が 1 の場合（分母 0）"
#   },
#   "補足": [
#     "p_o − p_e と 1 − p_e を整数の数え上げで計算し、丸め誤差を避ける",
#     "ラベルは比較できれば何でもよい（文字列・数値など。ハッシュ可能であること）"
#   ]
# }
def cohen_kappa(a, b):
    # 反復可能な入力を list にして、長さを何度も取得できるようにする
    a = list(a)
    b = list(b)

    # 長さ違い・空は評定として成立しないので例外にする
    if len(a) != len(b):
        raise ValueError("二つの列の長さが一致しません")
    n = len(a)
    if n == 0:
        raise ValueError("空の列は評定できません")

    # 完全に一致した件数（p_o × n に相当する）
    matches = sum(1 for x, y in zip(a, b) if x == y)

    # 各ラベルの出現数。偶然の一致は、同じラベルの出現数の積の和で求める
    count_a = Counter(a)
    count_b = Counter(b)

    # p_e × n² に相当する値（整数のまま扱う）
    chance_num = sum(count_a[label] * count_b.get(label, 0) for label in count_a)

    # 1 − p_e に相当する分母（n² − chance_num）。0 なら κ が定義できない
    denom = n * n - chance_num
    if denom == 0:
        raise ValueError("偶然の一致の割合が 1 のため κ を計算できません")

    # (p_o − p_e) / (1 − p_e) を、両方に n² を掛けた整数の式で計算する
    return (matches * n - chance_num) / denom
