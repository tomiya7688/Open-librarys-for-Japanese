"""文字単位の Shannon エントロピー（bit）と、正規化エントロピーを計算する（標準ライブラリのみ）。

式は Shannon（1948）の定義 H = -Σ p_i log2 p_i を、math.log2 だけを使って自前で書く。
文字は Unicode のコードポイント単位で数え、空白も数える。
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
#   "責務": {"_count_chars": "文字ごとの出現回数を数える"},
#   "処理": ["str を 1 コードポイントずつ数える", "出現回数の Counter を返す"],
#   "引数": {"text": "数える文字列（検査済みの str）"},
#   "戻り値": {"result": "文字をキー、出現回数を値とする Counter"},
#   "補足": ["空白と改行も数える", "Python の str の反復はコードポイント単位"]
# }
def _count_chars(text: str) -> Counter:
    # 空白や改行も含めて全部数える
    return Counter(text)


# {
#   "責務": {"shannon_entropy": "文字の出現確率から Shannon エントロピー（bit）を求める"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "空文字なら 0.0 を返す",
#     "文字ごとの出現回数を数える",
#     "各文字の確率 p = 回数 / 全体の文字数 を求める",
#     "H = -Σ p log2 p を計算する",
#     "種類が 1 つだけなら 0.0 を返す（-0.0 を避ける）"
#   ],
#   "引数": {"text": "エントロピーを求める文字列（str）"},
#   "戻り値": {"result": "Shannon エントロピー（bit、0.0 以上の float）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["文字は Unicode のコードポイント単位で数える", "空白も数える", "底は 2（bit）"]
# }
def shannon_entropy(text: str) -> float:
    # 型を先に確かめる
    _require_text(text)
    # 空文字は情報量 0 とする（ValueError にしない）
    if text == "":
        return 0.0
    counts = _count_chars(text)
    # 種類が 1 つだけなら、どの文字も確実に出るので 0.0 とする
    if len(counts) == 1:
        return 0.0
    total = len(text)
    h = 0.0
    # 各文字の確率 p を使って -p log2 p を足し上げる
    for n in counts.values():
        p = n / total
        h -= p * math.log2(p)
    return float(h)


# {
#   "責務": {"normalized_entropy": "Shannon エントロピーを文字種の数の対数で割り、0.0 以上 1.0 以下にする"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "空文字なら 0.0 を返す",
#     "種類が 1 つだけなら 0.0 を返す",
#     "shannon_entropy の値を log2(種類数) で割る",
#     "浮動小数点の誤差を 0.0 から 1.0 の範囲に収める"
#   ],
#   "引数": {"text": "正規化エントロピーを求める文字列（str）"},
#   "戻り値": {"result": "0.0 以上 1.0 以下の float"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["種類数は文字の異なり数（コードポイントの種類）", "log2(1) = 0 で割るのを避けるため、種類が 1 つのときは 0.0 とする"]
# }
def normalized_entropy(text: str) -> float:
    # 型を先に確かめる
    _require_text(text)
    # 空文字は 0.0 とする
    if text == "":
        return 0.0
    kinds = len(_count_chars(text))
    # 種類が 1 つだけのときは log2(1) = 0 で割れないので 0.0 とする
    if kinds == 1:
        return 0.0
    value = shannon_entropy(text) / math.log2(kinds)
    # 浮動小数点の誤差で範囲をはみ出した分を戻す
    return min(1.0, max(0.0, float(value)))
