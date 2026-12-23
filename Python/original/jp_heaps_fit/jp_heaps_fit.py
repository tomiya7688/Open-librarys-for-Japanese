"""文字列の語彙の増え方を Heaps の法則 V(n) = K n^β に当てはめ、K と β を推定する（標準ライブラリの math のみ）。

形態素解析や辞書は使わず、文字を 1 文字ずつ増やして異なり文字数を数える。
当てはめは両対数の最小二乗法を自前で書く。出典は Heaps（1978）の手法の説明。
"""

import math


# {
#   "責務": {"_check_text": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "検査する文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "text が str でない（bytes や None を含む）"},
#   "補足": ["bool も str ではないため、ここで弾かれる"]
# }
def _check_text(text) -> None:
    # str 以外は受け付けない（文字単位で数えるため）
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"vocabulary_growth": "文字数 n ごとの異なり文字数 V(n) の列を求める"},
#   "処理": [
#     "text が str であることを確かめる",
#     "先頭から 1 文字ずつ増やし、その時点までに現れた異なり文字の数を数える",
#     "(n, V(n)) を n の小さい順に並べた list にする"
#   ],
#   "引数": {"text": "語彙の増え方を調べる文字列（str）"},
#   "戻り値": {
#     "growth": "(文字数 n, 異なり文字数 V(n)) の list。空の文字列なら空の list"
#   },
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "n は 1 から len(text) まで増える",
#     "単位は文字そのもの。分かち書きや形態素解析は使わない"
#   ]
# }
def vocabulary_growth(text):
    _check_text(text)
    # これまでに現れた異なり文字の集合
    seen = set()
    growth = []
    # 1 文字ずつ読み進め、そのときの文字数 n と異なり文字数を記録する
    for n, char in enumerate(text, start=1):
        seen.add(char)
        growth.append((n, len(seen)))
    return growth


# {
#   "責務": {"_least_squares": "点列に対する直線 y = a x + c の最小二乗解を求める"},
#   "処理": [
#     "x と y の平均を求める",
#     "x の偏差の二乗和と、x と y の偏差の積の和から傾き a を求める",
#     "平均点を通るように切片 c を求める"
#   ],
#   "引数": {
#     "xs": "x の値の list（同じ値だけにならないこと）",
#     "ys": "y の値の list（xs と同じ長さ）"
#   },
#   "戻り値": {
#     "slope": "傾き a",
#     "intercept": "切片 c"
#   },
#   "エラー": {"ZeroDivisionError": "xs の値が全て同じ（呼び出し元で防ぐ）"},
#   "補足": ["heaps_fit は異なり文字数が 2 以上の文字列だけを使うため、xs の分散は 0 にならない"]
# }
def _least_squares(xs, ys):
    count = len(xs)
    mean_x = sum(xs) / count
    mean_y = sum(ys) / count
    # x の偏差の二乗和
    sxx = sum((x - mean_x) ** 2 for x in xs)
    # x と y の偏差の積の和
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    # 平均点 (mean_x, mean_y) を通る直線の切片
    intercept = mean_y - slope * mean_x
    return slope, intercept


# {
#   "責務": {"_r2": "当てはめた値に対する決定係数（R^2）を求める"},
#   "処理": [
#     "実測値の平均と、実測値の偏差の二乗和（全体の変動）を求める",
#     "実測値と当てはめ値の差の二乗和（残差の変動）を求める",
#     "1 から残差の変動 / 全体の変動を引く"
#   ],
#   "引数": {
#     "ys": "実測値の list（同じ値だけにならないこと）",
#     "preds": "当てはめ値の list（ys と同じ長さ）"
#   },
#   "戻り値": {"r2": "決定係数（1 に近いほど当てはまりが良い）"},
#   "エラー": {"ZeroDivisionError": "ys の値が全て同じ（呼び出し元で防ぐ）"},
#   "補足": ["最小二乗の当てはめでは、値は通常 0 以上 1 以下になる"]
# }
def _r2(ys, preds):
    mean_y = sum(ys) / len(ys)
    # 実測値の全体の変動
    ss_total = sum((y - mean_y) ** 2 for y in ys)
    # 残差の変動
    ss_residual = sum((y - p) ** 2 for y, p in zip(ys, preds))
    return 1.0 - ss_residual / ss_total


# {
#   "責務": {"heaps_fit": "文字列の語彙の増え方に Heaps の法則を当てはめ、K と β を推定する"},
#   "処理": [
#     "vocabulary_growth で (n, V(n)) の列を求める",
#     "異なり文字数（最後の V(n)）が 2 未満なら ValueError を送出する",
#     "log n と log V(n) の組を作る",
#     "両対数の最小二乗法で傾き β と切片 log K を求める",
#     "K を exp(切片) で求め、決定係数 r2 を計算する",
#     "キー beta・k・r2 の dict にして返す"
#   ],
#   "引数": {"text": "当てはめる文字列（str）"},
#   "戻り値": {
#     "result": "dict。beta は傾き β、k は係数 K、r2 は決定係数（いずれも float）"
#   },
#   "副作用": {"なし": "引数や外部の状態を変更しない"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "異なり文字数が 2 未満（空の文字列や 1 種類の文字の繰り返しを含む）"
#   },
#   "補足": [
#     "当てはめは n = 1 から len(text) までの全点を使う",
#     "戻り値の dict のキーは jp_zipf_fit と同じ形（beta・k・r2）に揃える"
#   ]
# }
def heaps_fit(text):
    # (n, V(n)) の列を求める（型の検査もここで行われる）
    growth = vocabulary_growth(text)
    # 文字列全体の異なり文字数（最後の V(n)。空なら 0）
    distinct = growth[-1][1] if growth else 0
    # 異なり文字数が 1 以下だと直線の当てはめができないため拒否する
    if distinct < 2:
        raise ValueError("異なり文字数が 2 以上の文字列である必要があります")

    # 両対数にした点列（V(n) は 1 以上なので log は定義できる）
    xs = [math.log(n) for n, _ in growth]
    ys = [math.log(v) for _, v in growth]
    # log V = log K + β log n の傾きと切片
    beta, log_k = _least_squares(xs, ys)
    # 当てはめ値と実測値から決定係数を求める
    preds = [log_k + beta * x for x in xs]
    r2 = _r2(ys, preds)
    return {"beta": float(beta), "k": math.exp(log_k), "r2": float(r2)}
