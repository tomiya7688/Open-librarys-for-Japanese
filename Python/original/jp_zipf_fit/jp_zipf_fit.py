"""文字の出現頻度の順位と頻度の関係を、両対数の最小二乗法で当てはめる（標準ライブラリのみ）。

Zipf（1935・1949）の経験則 頻度 ∝ 1 / 順位^s の傾き s を、log 順位と log 頻度の最小二乗直線から求める。
最小二乗法と決定係数は自前で書き、math.log だけを使う。
単位は Unicode のコードポイントで、空白も数える。
"""

import math
from collections import Counter


# {
#   "責務": {"_require_text": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない（bytes を含む）"},
#   "補足": ["公開関数の先頭で呼び、不正な入力を早く知らせる"]
# }
def _require_text(text) -> None:
    # str 以外（bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")


# {
#   "責務": {"_sorted_counts": "文字ごとの出現回数を、頻度の降順・同点はコードポイント順で並べる"},
#   "処理": [
#     "str を 1 コードポイントずつ数える",
#     "回数の多い順に並べ、回数が同じなら文字のコードポイント順に並べる"
#   ],
#   "引数": {"text": "数える文字列（検査済みの str）"},
#   "戻り値": {"result": "(文字, 回数) の list（頻度の降順、同点はコードポイント順）"},
#   "補足": ["空文字なら空の list を返す", "順位の割り当ての基準になる"]
# }
def _sorted_counts(text: str) -> list:
    # 回数の負数で降順にし、同点は文字（コードポイント順）で昇順にする
    counts = Counter(text)
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


# {
#   "責務": {"rank_frequency": "文字の順位と頻度の組を、頻度の高い順に返す"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "文字ごとの回数を頻度の降順（同点はコードポイント順）に並べる",
#     "1 から始まる順位と頻度の組を作る"
#   ],
#   "引数": {"text": "順位と頻度を求める文字列（str）"},
#   "戻り値": {"result": "(順位, 頻度) の list。順位は 1 から始まる int、頻度は int"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "空文字なら空の list を返す",
#     "同点の文字の順序は結果に現れないが、順位の割り当てはコードポイント順である"
#   ]
# }
def rank_frequency(text: str) -> list:
    # 型を先に確かめる
    _require_text(text)
    # 順位は 1 から振り、頻度はそのまま使う
    return [
        (rank, count)
        for rank, (_, count) in enumerate(_sorted_counts(text), start=1)
    ]


# {
#   "責務": {"zipf_fit": "log 順位と log 頻度の最小二乗直線から Zipf の傾きと決定係数を求める"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "相異なる文字が 2 種類未満なら ValueError を送出する",
#     "x = log(順位)、y = log(頻度) を作る",
#     "傾き s = Σ(x-x̄)(y-ȳ) / Σ(x-x̄)^2、切片 = ȳ - s x̄ を求める",
#     "決定係数 r2 = 1 - SS_res / SS_tot を求める",
#     "全文字の頻度が同じなら、傾き 0.0・切片 log(頻度)・r2 1.0 とする"
#   ],
#   "引数": {"text": "当てはめる文字列（str）"},
#   "戻り値": {
#     "result": {
#       "s": "傾き（float、理想的な Zipf なら約 -1）",
#       "intercept": "切片（float、log 頻度の軸との交点）",
#       "r2": "決定係数（float、1.0 が完全な当てはまり）"
#     }
#   },
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "相異なる文字が 2 種類未満（傾きが定まらない）"
#   },
#   "補足": [
#     "文字は Unicode のコードポイント単位で数え、空白も数える",
#     "全文字の頻度が同じときは SS_tot が 0 になり式が定まらないため、直線は水平で完全に当てはまるとみなす",
#     "底は自然対数（math.log）だが、傾きは底によらない"
#   ]
# }
def zipf_fit(text: str) -> dict:
    # 型を先に確かめる
    _require_text(text)
    pairs = _sorted_counts(text)
    # 種類が 1 つだけだと順位が 1 つしかなく、傾きが定まらない
    if len(pairs) < 2:
        raise ValueError("相異なる文字が 2 種類以上必要です")

    # 両対数の座標を作る（順位は 1 から、頻度は 1 以上の整数）
    xs = [math.log(rank) for rank in range(1, len(pairs) + 1)]
    ys = [math.log(count) for _, count in pairs]

    # 全文字の頻度が同じなら、傾きは 0、切片は log 頻度、決定係数は 1 とする
    if len({count for _, count in pairs}) == 1:
        return {"s": 0.0, "intercept": ys[0], "r2": 1.0}

    n = len(xs)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n

    # 最小二乗直線の傾きと切片
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x

    # 決定係数 r2 = 1 - SS_res / SS_tot
    ss_res = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - mean_y) ** 2 for y in ys)
    r2 = 1.0 - ss_res / ss_tot

    return {"s": slope, "intercept": intercept, "r2": r2}
