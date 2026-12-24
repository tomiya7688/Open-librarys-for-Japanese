"""ベータ・二項モデルで二つの成功率を比較するモジュールです。

標準ライブラリ random のみを使い、事前分布は Beta(1,1) に固定します。
"""

import random


# {
#   "責務": "整数の引数が bool ではない int であることと、下限を満たすことを検査する",
#   "処理": "bool と int 以外の型は TypeError、下限未満は ValueError を送出する",
#   "引数": {
#     "name": "エラー表示に使う引数名（文字列）",
#     "value": "検査する値",
#     "minimum": "許容する最小値（int）"
#   },
#   "戻り値": "なし（検査が通れば何もしない）",
#   "エラー": "型が違えば TypeError、下限未満なら ValueError",
#   "補足": "bool は int の下位型のため、明示的に除外する"
# }
def _validate_int(name, value, minimum):
    # bool は int の下位型なので、先に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")


# {
#   "責務": "B の成功率が A より高い事後確率を、モンテカルロ法で求める",
#   "処理": "A と B のそれぞれの事後分布 Beta(1 + 成功, 1 + 失敗) から samples 回乱数を引き、B の方が大きかった割合を返す",
#   "引数": {
#     "a_success": "A の成功数（0 以上の int）",
#     "a_trials": "A の試行数（1 以上の int）",
#     "b_success": "B の成功数（0 以上の int）",
#     "b_trials": "B の試行数（1 以上の int）",
#     "samples": "乱数を引く回数（1 以上の int）",
#     "seed": "乱数の種（int または None。指定すると結果が再現される）"
#   },
#   "戻り値": "B の事後が A の事後より大きかった割合（0 以上 1 以下の float）",
#   "エラー": "成功数が試行数を超える、または値が範囲外なら ValueError。bool や型が違えば TypeError",
#   "補足": "事前分布は Beta(1,1) に固定する。結果はモンテカルロ近似のため、samples が少ないと誤差が大きくなる。外部ライブラリには依存しない"
# }
def prob_b_better(a_success, a_trials, b_success, b_trials, samples, seed):
    # 型をすべて先に検査してから、値の範囲を検査する
    _validate_int("a_success", a_success, 0)
    _validate_int("a_trials", a_trials, 1)
    _validate_int("b_success", b_success, 0)
    _validate_int("b_trials", b_trials, 1)
    _validate_int("samples", samples, 1)
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise TypeError("seed は int または None で指定してください")

    if a_success > a_trials:
        raise ValueError("a_success は a_trials 以下で指定してください")
    if b_success > b_trials:
        raise ValueError("b_success は b_trials 以下で指定してください")

    # 失敗数は試行数から成功数を引いて求める
    a_failure = a_trials - a_success
    b_failure = b_trials - b_success

    # seed を指定すると、同じ入力で同じ乱数列になる
    rng = random.Random(seed)

    wins = 0
    for _ in range(samples):
        # 各サンプルで A と B の成功率を事後分布から一つずつ引く
        a_rate = rng.betavariate(1 + a_success, 1 + a_failure)
        b_rate = rng.betavariate(1 + b_success, 1 + b_failure)
        if b_rate > a_rate:
            wins += 1

    return wins / samples
