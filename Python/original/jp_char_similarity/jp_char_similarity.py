"""2 つの文字列の文字 2-gram による Dice 係数の類似度を求める。

外部依存はなく、標準ライブラリだけを使います。形態素解析は行いません。
"""

# {
#   "責務": {
#     "bigrams": "文字列から隣接する 2 文字の組（2-gram）の集合を作る",
#     "dice_similarity": "2 つの文字列の 2-gram 集合から Dice 係数（0.0〜1.0）を求める"
#   },
#   "処理": [
#     "引数が str か検証する",
#     "隣接する 2 文字を切り出して frozenset にまとめる",
#     "両方の集合が空なら 1.0 を返す",
#     "共通要素数から 2|X∩Y| / (|X|+|Y|) を計算して返す"
#   ],
#   "引数": {
#     "text": "2-gram を作る対象の文字列",
#     "a": "比較する文字列その 1",
#     "b": "比較する文字列その 2"
#   },
#   "戻り値": {
#     "bigrams": "2-gram の frozenset。1 文字以下の入力では空の frozenset",
#     "dice_similarity": "Dice 係数の float（0.0〜1.0）"
#   },
#   "エラー": {
#     "TypeError": "引数が str 以外のとき"
#   },
#   "補足": [
#     "大文字と小文字、全角と半角は区別する（正規化はしない）",
#     "出典は Dice (1945) の定義である"
#   ]
# }
def bigrams(text):
    # 引数が str でなければ TypeError を送出する
    if not isinstance(text, str):
        raise TypeError("text は str でなければなりません")
    # 隣接する 2 文字を切り出す（1 文字以下なら範囲が空になる）
    return frozenset(text[i:i + 2] for i in range(len(text) - 1))


# {
#   "責務": {
#     "dice_similarity": "2 つの文字列の 2-gram 集合から Dice 係数を求める"
#   },
#   "処理": [
#     "両方の引数が str か検証する",
#     "それぞれの 2-gram 集合を作る",
#     "両方の集合が空なら 1.0 を返す",
#     "共通要素数から Dice 係数を計算して返す"
#   ],
#   "引数": {
#     "a": "比較する文字列その 1",
#     "b": "比較する文字列その 2"
#   },
#   "戻り値": {
#     "similarity": "Dice 係数の float（0.0〜1.0）"
#   },
#   "エラー": {
#     "TypeError": "a または b が str 以外のとき"
#   },
#   "補足": [
#     "片方だけが 1 文字以下なら 2-gram が無いため 0.0 を返す",
#     "対称性があり、dice_similarity(a, b) と dice_similarity(b, a) は同じ値になる"
#   ]
# }
def dice_similarity(a, b):
    # 2-gram 集合を作る（型の検証は bigrams が行う）
    x = bigrams(a)
    y = bigrams(b)
    # 両方とも 2-gram が無い場合は、同じ（空）とみなして 1.0 にする
    if not x and not y:
        return 1.0
    # 共通の 2-gram 数
    common = len(x & y)
    # Dice 係数 2|X∩Y| / (|X|+|Y|)。両方が空ではないので分母は 0 にならない
    return 2.0 * common / (len(x) + len(y))
