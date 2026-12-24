import math
import random


# {
#   "責務": {
#     "_is_real": "値が bool を除く実数（int または float）かを判定する"
#   },
#   "引数": {
#     "value": "判定する値"
#   },
#   "戻り値": {
#     "判定結果": "実数なら True、それ以外は False"
#   },
#   "補足": [
#     "bool は int の部分類だが、数値として扱わない"
#   ]
# }
def _is_real(value):
    # bool を除外してから int または float かを判定する
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# {
#   "責務": {
#     "_percentile": "昇順に並んだ統計量の列から、割合 p に当たる値を線形補間で求める"
#   },
#   "処理": [
#     "位置 p * (要素数 - 1) を求める",
#     "前後の 2 要素を取り出す",
#     "小数部で 2 要素の間を線形補間する"
#   ],
#   "引数": {
#     "sorted_values": "昇順に並んだ統計量の列（空でないこと）",
#     "p": "0 以上 1 以下の割合"
#   },
#   "戻り値": {
#     "値": "割合 p に対応するパーセンタイルの値"
#   },
#   "補足": [
#     "p が 0 なら最小値、1 なら最大値を返す"
#   ]
# }
def _percentile(sorted_values, p):
    # 要素数が 1 のときも位置 0 として扱う
    m = len(sorted_values)
    # 割合 p に対応する小数位置
    pos = p * (m - 1)
    # 位置の整数部（下側の要素番号）
    lo = math.floor(pos)
    # 上側の要素番号。末尾を超えないように制限する
    hi = min(lo + 1, m - 1)
    # 小数部（2 要素の間の割合）
    frac = pos - lo
    # 線形補間の結果を返す
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * frac


# {
#   "責務": {
#     "bootstrap_ci": "標本から復元抽出した統計量の分布を作り、パーセンタイル法で信頼区間の下限と上限を求める"
#   },
#   "処理": [
#     "引数（values・statistic・n_resamples・confidence・seed）を検査する",
#     "seed を使う random.Random で values から復元抽出を n_resamples 回行う",
#     "各再標本に statistic を適用して統計量の分布を作る",
#     "分布を昇順に並べ、両側 (1 - confidence) / 2 の位置を線形補間で求める",
#     "(下限, 上限) を返す"
#   ],
#   "引数": {
#     "values": "1 以上の数値（int または float）の列。有限値のみ",
#     "statistic": "数値の列を受け取り数値を返す呼び出し可能なオブジェクト",
#     "n_resamples": "復元抽出の回数。1 以上の int",
#     "confidence": "信頼水準。0 より大きく 1 未満の float",
#     "seed": "乱数の種。int。同じ値なら同じ結果になる"
#   },
#   "戻り値": {
#     "(下限, 上限)": "統計量の分布のパーセンタイル法による信頼区間の 2 要素のタプル"
#   },
#   "例外": {
#     "ValueError": "values が空、要素が有限の数値でない、n_resamples が 0 以下、confidence が 0 以下または 1 以上",
#     "TypeError": "values が数値の列でない、n_resamples・seed が int でない、confidence が数値でない、statistic が呼び出し不可"
#   },
#   "補足": [
#     "パーセンタイル区間は Efron（1979）の定義どおり、再標本の統計量の分位点をそのまま区間とする",
#     "パーセンタイルは線形補間で求め、端点（0 と 1）は分布の最小値と最大値になる",
#     "標準ライブラリのみを使う"
#   ]
# }
def bootstrap_ci(values, statistic, n_resamples, confidence, seed):
    # 元の列を固定してから検査する（呼び出し側の変更の影響を受けないため）
    data = list(values)
    # 空の標本は区間を作れない
    if len(data) == 0:
        raise ValueError("values は 1 以上の要素が必要です")
    # 各要素が有限の数値であることを確かめる
    for v in data:
        if not _is_real(v):
            raise TypeError("values は数値の列である必要があります")
        if not math.isfinite(v):
            raise ValueError("values は有限の数値である必要があります")
    # statistic は呼び出し可能なものだけ受け付ける
    if not callable(statistic):
        raise TypeError("statistic は呼び出し可能である必要があります")
    # n_resamples は 1 以上の int
    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int):
        raise TypeError("n_resamples は int である必要があります")
    if n_resamples < 1:
        raise ValueError("n_resamples は 1 以上である必要があります")
    # confidence は 0 より大きく 1 未満の数値
    if not _is_real(confidence):
        raise TypeError("confidence は数値である必要があります")
    if not (0 < confidence < 1):
        raise ValueError("confidence は 0 より大きく 1 未満である必要があります")
    # seed は int である必要がある
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int である必要があります")

    # seed から乱数生成器を作り、同じ seed で同じ抽出になるようにする
    rng = random.Random(seed)
    # 統計量の分布を入れる列
    stats = []
    # 元の標本と同じ大きさの復元抽出を n_resamples 回行う
    for _ in range(n_resamples):
        resample = rng.choices(data, k=len(data))
        stats.append(statistic(resample))

    # パーセンタイルを求めるため昇順に並べる
    stats.sort()
    # 両側の有意水準（例: 信頼水準 0.95 なら 0.05）
    alpha = 1.0 - confidence
    # 下限と上限の割合
    lower = _percentile(stats, alpha / 2)
    upper = _percentile(stats, 1 - alpha / 2)
    return (lower, upper)
