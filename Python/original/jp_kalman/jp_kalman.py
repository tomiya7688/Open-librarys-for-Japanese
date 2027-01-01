"""1 次元の、定常とは限らない線形系のカルマンフィルタ（標準ライブラリの math のみ）。

状態遷移 a・観測係数 h・プロセス雑音の分散 q・観測雑音の分散 r を、スカラーまたは時刻ごとの列で与える。
式は Kalman（1960）のフィルタ方程式を 1 次元で書いたもの。
"""

import math

# {
#   "責務": {"_check_real": "有限な実数（bool を除く int・float）であることを確かめる"},
#   "処理": [
#     "bool または int・float 以外なら TypeError を送出する",
#     "NaN・無限大なら ValueError を送出する"
#   ],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラーメッセージに使う表示名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "数値でない、または bool である",
#     "ValueError": "NaN または無限大である"
#   }
# }
def _check_real(value, name) -> None:
    # bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float である必要があります")
    # NaN と無限大は計算を壊すため拒否する
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数である必要があります")


# {
#   "責務": {"_check_positive": "有限で 0 より大きい実数であることを確かめる"},
#   "処理": [
#     "_check_real で数値として検査する",
#     "0 以下なら ValueError を送出する"
#   ],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラーメッセージに使う表示名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "数値でない、または bool である",
#     "ValueError": "NaN・無限大・0 以下である"
#   },
#   "補足": ["分散の q・r と初期分散 p0 は正である必要があるため使う"]
# }
def _check_positive(value, name) -> None:
    _check_real(value, name)
    if value <= 0:
        raise ValueError(f"{name} は 0 より大きい必要があります")


# {
#   "責務": {"_expand": "スカラーまたは列のパラメータを、時刻ごとの列に揃える"},
#   "処理": [
#     "値が list か tuple なら、長さが n と一致するか確かめる",
#     "各要素を check で検査し、list にして返す",
#     "スカラーなら検査して、n 個の同じ値の list にする"
#   ],
#   "引数": {
#     "value": "スカラー、または時刻ごとの list・tuple",
#     "n": "観測の個数（時刻の数）",
#     "check": "1 つの値を検査する関数（_check_real または _check_positive）",
#     "name": "エラーメッセージに使う表示名"
#   },
#   "戻り値": {"column": "長さ n の値の list"},
#   "エラー": {
#     "TypeError": "値または要素が数値でない、または bool である",
#     "ValueError": "列の長さが n と違う、または検査で範囲外"
#   }
# }
def _expand(value, n, check, name):
    # 列で与えられた場合は、時刻の数と長さが一致していなければならない
    if isinstance(value, (list, tuple)):
        if len(value) != n:
            raise ValueError(f"{name} の長さは観測の個数 {n} と一致する必要があります")
        for item in value:
            check(item, name)
        return list(value)
    # スカラーの場合は全時刻で同じ値を使う
    check(value, name)
    return [value] * n


# {
#   "責務": {"_check_observations": "観測列を検査し、時刻ごとの値の list にする"},
#   "処理": [
#     "list・tuple 以外なら TypeError を送出する",
#     "各要素が None なら欠損として通す",
#     "None 以外の要素は有限な実数として検査する"
#   ],
#   "引数": {"observations": "観測の列（要素は数値または None）"},
#   "戻り値": {"observed": "観測の list（欠損は None のまま）"},
#   "エラー": {
#     "TypeError": "list・tuple でない、または要素が数値でも None でもない",
#     "ValueError": "要素が NaN または無限大"
#   }
# }
def _check_observations(observations):
    if not isinstance(observations, (list, tuple)):
        raise TypeError("observations は list か tuple である必要があります")
    observed = []
    for value in observations:
        # None は欠損として、その時刻では予測のみを行う
        if value is not None:
            _check_real(value, "observations の要素")
        observed.append(value)
    return observed


# {
#   "責務": {"kalman_filter": "1 次元のカルマンフィルタで、各時刻の推定値と推定分散を求める"},
#   "処理": [
#     "観測列と各パラメータを検査し、時刻ごとの列に揃える",
#     "初期の推定値 x0 と推定分散 p0 を設定する",
#     "各時刻で予測する: x = a * x、p = a * a * p + q",
#     "観測が None なら更新せず、予測の値を記録する",
#     "観測があれば、カルマンゲイン k = p * h / (h * h * p + r) で更新する",
#     "更新後の分散は p = r * p / (h * h * p + r) とし、推定値と分散を記録する"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple。要素は数値、欠損は None）",
#     "a": "状態遷移の係数。スカラーか時刻ごとの列（既定値 1.0）",
#     "h": "観測係数。スカラーか時刻ごとの列（既定値 1.0）",
#     "q": "プロセス雑音の分散。0 より大きいスカラーか列（既定値 1.0）",
#     "r": "観測雑音の分散。0 より大きいスカラーか列（既定値 1.0）",
#     "x0": "初期の推定値（既定値 0.0）",
#     "p0": "初期の推定分散。0 より大きい値（既定値 1.0）"
#   },
#   "戻り値": {
#     "estimates": "各時刻の推定値の list",
#     "variances": "各時刻の推定分散の list（0 より大きい）"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "q・r・p0 が 0 以下、数値が NaN・無限大、列の長さが観測と違う"
#   },
#   "補足": [
#     "観測が空なら ([], []) を返す",
#     "欠損の時刻では分散が大きくなる（予測のみのため）",
#     "時刻ごとの列を渡すと、定常ではない系として扱う"
#   ]
# }
def kalman_filter(observations, a=1.0, h=1.0, q=1.0, r=1.0, x0=0.0, p0=1.0):
    # 観測列を検査する
    observed = _check_observations(observations)
    n = len(observed)
    # 各パラメータを時刻ごとの列に揃える（スカラーなら全時刻で同じ値）
    a_col = _expand(a, n, _check_real, "a")
    h_col = _expand(h, n, _check_real, "h")
    q_col = _expand(q, n, _check_positive, "q")
    r_col = _expand(r, n, _check_positive, "r")
    _check_real(x0, "x0")
    _check_positive(p0, "p0")

    # 観測が空なら、推定値も分散も空の列
    if n == 0:
        return [], []

    # 初期状態（推定値と推定分散）
    x = float(x0)
    p = float(p0)
    estimates = []
    variances = []
    for t in range(n):
        a_t, h_t, q_t, r_t = a_col[t], h_col[t], q_col[t], r_col[t]

        # 予測：状態と分散を時刻 t へ進める
        x = a_t * x
        p = a_t * a_t * p + q_t

        # 欠損の時刻は観測で更新できないため、予測の値をそのまま記録する
        z = observed[t]
        if z is None:
            estimates.append(x)
            variances.append(p)
            continue

        # 更新：カルマンゲインで観測との差を補正する
        gain = p * h_t / (h_t * h_t * p + r_t)
        x = x + gain * (z - h_t * x)
        # p * r / (h^2 p + r) と書くと、分母が正なので分散は正のまま残る
        p = r_t * p / (h_t * h_t * p + r_t)
        estimates.append(x)
        variances.append(p)

    return estimates, variances
