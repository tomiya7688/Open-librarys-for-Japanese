"""文字列の条件付きエントロピーから、エントロピー率（1 文字あたりの情報量の推定）を求める（標準ライブラリの math と collections のみ）。

形態素解析や外部の辞書は使わず、文字の n-gram の経験分布から計算する。
式は Shannon（1948）の条件付きエントロピーの説明から自前で書く。
"""

import math
from collections import Counter


# {
#   "責務": {"_check_text": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "検査する文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["bool や None も str ではないため弾かれる"]
# }
def _check_text(text) -> None:
    # str 以外（None や bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_check_order": "order が 1 以上の int であることを確かめる"},
#   "処理": [
#     "int でない、または bool であれば TypeError を送出する",
#     "1 未満であれば ValueError を送出する"
#   ],
#   "引数": {"order": "検査する次数"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "order が int でない、または bool である",
#     "ValueError": "order が 1 未満"
#   },
#   "補足": ["bool は int の部分類だが、フラグを次数として渡した誤りを防ぐため拒否する"]
# }
def _check_order(order) -> None:
    # bool は int の一種なので、先に明示的に弾く
    if isinstance(order, bool) or not isinstance(order, int):
        raise TypeError("order は int である必要があります")
    # 次数は 1 以上（0 以下では条件付きエントロピーが定義されない）
    if order < 1:
        raise ValueError("order は 1 以上である必要があります")


# {
#   "責務": {"_block_entropy": "文字の n-gram の経験分布からシャノンエントロピーを計算する"},
#   "処理": [
#     "n が 0 なら 0.0 を返す（空の文脈のエントロピー）",
#     "先頭から 1 文字ずつずらして長さ n の部分文字列を数える",
#     "各 n-gram の出現確率 p を求め、-p * log2(p) を足し合わせる"
#   ],
#   "引数": {
#     "text": "対象の文字列（str を前提とする）",
#     "n": "n-gram の長さ（0 以上の int を前提とする）"
#   },
#   "戻り値": {"entropy": "n-gram の経験エントロピー（ビット、0.0 以上の float）"},
#   "補足": [
#     "長さ n の窓が 1 つも無いときは、数える対象が無いので 0.0 を返す",
#     "対数の底は 2 で、単位はビットになる"
#   ]
# }
def _block_entropy(text, n):
    # 空の文脈（n が 0）のエントロピーは 0 とする
    if n == 0:
        return 0.0
    # 長さ n の窓を 1 文字ずつずらして集める（重複を数える）
    windows = [text[i:i + n] for i in range(len(text) - n + 1)]
    counts = Counter(windows)
    total = len(windows)
    entropy = 0.0
    # 各 n-gram の出現確率からシャノンエントロピーを足し合わせる
    for count in counts.values():
        p = count / total
        entropy -= p * math.log2(p)
    return entropy


# {
#   "責務": {"conditional_entropy": "order 次の条件付きエントロピー H(X_n | 直前 order-1 文字) を推定する"},
#   "処理": [
#     "text と order の型と範囲を確かめる",
#     "text が空文字なら 0.0 を返す",
#     "text の長さが order 未満なら ValueError を送出する",
#     "長さ order の n-gram のエントロピーを求める",
#     "長さ order-1 の n-gram のエントロピーを求める（order が 1 のときは 0.0）",
#     "2 つの差分を取り、負になった場合は 0.0 にする"
#   ],
#   "引数": {
#     "text": "対象の文字列（str）",
#     "order": "次数（1 以上の int）。1 なら文字の出現分布のエントロピー"
#   },
#   "戻り値": {"entropy": "条件付きエントロピーの推定値（ビット、0.0 以上の float）"},
#   "エラー": {
#     "TypeError": "text が str でない、または order が int でない（bool を含む）",
#     "ValueError": "order が 1 未満、または text の長さが order 未満"
#   },
#   "補足": [
#     "H(X_n | X_1..X_{n-1}) を、n-gram と (n-1)-gram のエントロピーの差分で推定する",
#     "有限長の文字列では差分がわずかに負になることがあるため、0.0 に丸める",
#     "同じ文字が続く文字列では 0.0 になり、全部違う文字では order 1 の結果が大きくなる"
#   ]
# }
def conditional_entropy(text, order):
    # 引数の型と範囲を先に確かめる
    _check_text(text)
    _check_order(order)

    # 空文字は情報量が無いので 0.0 とする（長さの検査より先に判定する）
    if text == "":
        return 0.0
    # 次の文字を予測する窓が 1 つも取れない場合は規則により ValueError
    if len(text) < order:
        raise ValueError("text の長さは order 以上である必要があります")

    # order 文字の並びのエントロピー
    h_order = _block_entropy(text, order)
    # 直前 order-1 文字の並びのエントロピー（order が 1 のときは 0.0）
    h_prev = _block_entropy(text, order - 1)
    # 差分が H(X_n | 直前 order-1 文字) の推定値になる
    difference = h_order - h_prev
    # 有限標本の誤差で負になった場合は 0.0 にする
    return max(0.0, difference)


# {
#   "責務": {"entropy_rate": "order 次の条件付きエントロピーから、1 文字あたりのエントロピー率を推定する"},
#   "処理": ["conditional_entropy に引数をそのまま渡し、その結果を返す"],
#   "引数": {
#     "text": "対象の文字列（str）",
#     "order": "次数（1 以上の int、既定 2）"
#   },
#   "戻り値": {"rate": "エントロピー率の推定値（ビット、0.0 以上の float）"},
#   "エラー": {
#     "TypeError": "text が str でない、または order が int でない（bool を含む）",
#     "ValueError": "order が 1 未満、または text の長さが order 未満"
#   },
#   "補足": ["エントロピー率は n 次の条件付きエントロピーの推定として扱う", "空文字は 0.0 になる"]
# }
def entropy_rate(text, order=2):
    # 条件付きエントロピーの推定をそのままエントロピー率として使う
    return conditional_entropy(text, order)
