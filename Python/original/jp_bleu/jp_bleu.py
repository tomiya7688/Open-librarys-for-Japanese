"""BLEU スコアを計算するモジュールです。標準ライブラリのみを使います。"""

import math
from collections import Counter


# {
# "責務": { "_ngram_counts": "トークン列から長さ n の n-gram ごとの出現数を数える" },
# "処理": ["長さ n の部分列を先頭から順に取り出す", "出現数を Counter にまとめて返す"],
# "引数": {
#   "tokens": "トークンのリスト",
#   "n": "n-gram の長さ（1 以上の整数）"
# },
# "戻り値": { "counts": "n-gram をキー、出現数を値とする Counter" },
# "補足": ["トークン列が n より短いときは空の Counter を返す"]
# }
def _ngram_counts(tokens, n):
    # 長さ n の部分列を先頭から取り出して数える（短すぎれば何も出ない）
    return Counter(tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1))


# {
# "責務": { "bleu": "候補と複数の参照から BLEU スコア（0 以上 1 以下）を計算する" },
# "処理": [
#   "max_n と入力の型・空チェックを行う",
#   "n = 1..max_n ごとに、参照の出現数で頭打ちした修正 n-gram 精度を求める",
#   "精度の対数の平均を取り、幾何平均を作る",
#   "候補長 c と最も近い参照長 r から短さの罰則を求め、掛ける"
# ],
# "引数": {
#   "candidate": "候補のトークン列（空でないもの）",
#   "references": "参照のトークン列のリスト（空でないものを 1 つ以上）",
#   "max_n": "使う n-gram の最大長（1 以上の int。bool は不可）"
# },
# "戻り値": { "score": "0 以上 1 以下の BLEU スコア（float）" },
# "エラー": {
#   "TypeError": "max_n が int でない、または bool である",
#   "ValueError": "max_n が 1 未満、候補または参照が空、参照が 1 つもない"
# },
# "補足": [
#   "n-gram 精度の分子は、各参照での出現数の最大値で頭打ち（clipping）にする",
#   "ある n で一致が 0 件なら精度が 0 になるため、スコアは 0.0 を返す",
#   "短さの罰則は exp(1 - r/c)（c > r のとき 1）。r は c に最も近い参照長で、同距離なら短い方",
#   "全参照の最大値で頭打ちするため、参照の並び順には依存しない"
# ]
# }
def bleu(candidate, references, max_n):
    # 入力を一度リストにして、以降の処理で同じ列を何度も読めるようにする
    cand = list(candidate)
    refs = [list(ref) for ref in references]

    # max_n は bool を含めて int 以外を拒否する（bool は int のサブクラスのため個別に判定）
    if isinstance(max_n, bool) or not isinstance(max_n, int):
        raise TypeError("max_n は int である必要があります")
    if max_n < 1:
        raise ValueError("max_n は 1 以上である必要があります")

    # 候補と参照は空でないトークン列である必要がある
    if len(cand) == 0:
        raise ValueError("候補は空にできません")
    if len(refs) == 0:
        raise ValueError("参照は 1 つ以上必要です")
    if any(len(ref) == 0 for ref in refs):
        raise ValueError("参照は空にできません")

    # 各 n の対数精度を足し合わせる（積の対数を取ることで幾何平均を計算する）
    log_sum = 0.0
    for n in range(1, max_n + 1):
        cand_counts = _ngram_counts(cand, n)
        total = sum(cand_counts.values())
        # 候補に長さ n の部分列が無ければ精度は 0 になる
        if total == 0:
            return 0.0

        # 全参照の中での各 n-gram の最大出現数（頭打ちの上限）
        max_ref_counts = Counter()
        for ref in refs:
            for gram, count in _ngram_counts(ref, n).items():
                if count > max_ref_counts[gram]:
                    max_ref_counts[gram] = count

        # 候補の出現数を参照の上限で頭打ちにしてから合計する
        clipped = sum(min(count, max_ref_counts[gram]) for gram, count in cand_counts.items())
        # 一致が 0 件なら対数が定義できないため、スコアは 0 になる
        if clipped == 0:
            return 0.0
        log_sum += math.log(clipped / total)

    # 精度の幾何平均（対数の平均を exp で戻す）
    geometric_mean = math.exp(log_sum / max_n)

    # 候補長に最も近い参照長を選ぶ（距離が同じなら短い方）
    c = len(cand)
    r = min((len(ref) for ref in refs), key=lambda length: (abs(length - c), length))

    # 候補が参照より長ければ罰則なし、短ければ exp(1 - r/c) で減点する
    if c > r:
        brevity_penalty = 1.0
    else:
        brevity_penalty = math.exp(1 - r / c)

    return geometric_mean * brevity_penalty
