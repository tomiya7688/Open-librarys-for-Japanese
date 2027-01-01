# 適合率・再現率・F値を、正解と予測のラベル列から求めるモジュール。
# 標準ライブラリのみを使う。
import math


# {
#   "責務": { "f_measure": "正解ラベル列と予測ラベル列から適合率・再現率・F値を求める" },
#   "処理": [
#     "beta が有限の正の実数であることを検証する",
#     "正解と予測の長さが一致することを検証する",
#     "各ラベルが int かつ 0 か 1 であることを検証する",
#     "tp・fp・fn の件数を数える",
#     "適合率と再現率を求め、分母が 0 なら 0.0 とする",
#     "F値を求め、分母が 0 なら 0.0 とする"
#   ],
#   "引数": {
#     "truth": "正解ラベル（0 か 1）の列",
#     "predicted": "予測ラベル（0 か 1）の列。truth と同じ長さであること",
#     "beta": "重み。0 より大きい有限の実数。1 なら適合率と再現率を同じ重みで扱う"
#   },
#   "戻り値": {
#     "precision": "適合率 tp / (tp + fp)。分母が 0 なら 0.0",
#     "recall": "再現率 tp / (tp + fn)。分母が 0 なら 0.0",
#     "f_measure": "F値 (1 + beta^2) P R / (beta^2 P + R)。分母が 0 なら 0.0"
#   },
#   "エラー": {
#     "TypeError": "beta が bool や実数以外の場合、またはラベルが int 以外の場合",
#     "ValueError": "beta が 0 以下または有限でない場合、ラベルが 0 でも 1 でもない場合、長さが違う場合"
#   },
#   "補足": [
#     "戻り値は (適合率, 再現率, F値) の順のタプル",
#     "F値は P と R が両方 0 のときだけ分母が 0 になる"
#   ]
# }
def f_measure(truth, predicted, beta):
    # beta の型と値を検証する。bool は int の部分類なので先に弾く
    if isinstance(beta, bool) or not isinstance(beta, (int, float)):
        raise TypeError("beta は実数で指定してください")
    if not math.isfinite(beta) or beta <= 0:
        raise ValueError("beta は 0 より大きい有限の実数で指定してください")

    # 入力を一度リストにして、長さの確認と走査を同じ列で行う
    truth_list = list(truth)
    predicted_list = list(predicted)
    if len(truth_list) != len(predicted_list):
        raise ValueError("truth と predicted の長さが一致しません")

    # 各ラベルの型と値を確認する
    for label in truth_list + predicted_list:
        if isinstance(label, bool) or not isinstance(label, int):
            raise TypeError("ラベルは int（0 か 1）で指定してください")
        if label not in (0, 1):
            raise ValueError("ラベルは 0 か 1 で指定してください")

    # 真陽性・偽陽性・偽陰性の件数を数える
    tp = 0
    fp = 0
    fn = 0
    for t, p in zip(truth_list, predicted_list):
        if t == 1 and p == 1:
            tp += 1
        elif t == 0 and p == 1:
            fp += 1
        elif t == 1 and p == 0:
            fn += 1

    # 適合率。予測が陽性になった件数が 0 のときは 0.0 とする
    precision_denominator = tp + fp
    precision = tp / precision_denominator if precision_denominator > 0 else 0.0

    # 再現率。正解が陽性の件数が 0 のときは 0.0 とする
    recall_denominator = tp + fn
    recall = tp / recall_denominator if recall_denominator > 0 else 0.0

    # F値の分母 beta^2 P + R。P と R が両方 0 のときだけ 0 になる
    beta_squared = beta * beta
    f_denominator = beta_squared * precision + recall
    if f_denominator == 0:
        f_value = 0.0
    else:
        f_value = (1 + beta_squared) * precision * recall / f_denominator

    return (precision, recall, f_value)
