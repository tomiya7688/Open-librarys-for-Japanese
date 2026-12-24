"""文字 2-gram の連語（共起の強さ）を PMI・カイ二乗・対数尤度比で測るモジュールです。

外部の辞書や形態素解析には頼らず、文字列の文字の並びだけから計算します。
"""

import math
from collections import Counter

# 指定できる measure の名前の一覧です。
_MEASURES = ("pmi", "chi_square", "log_likelihood")


# 以下の JSON 風コメントは宣言の直前に置く。
# {
#   "責務": { "_validate_text": "text が 2 文字以上の str であることを検証する" },
#   "処理": [
#     "型が str でなければ TypeError にする",
#     "文字数が 2 未満なら ValueError にする"
#   ],
#   "引数": { "text": "検証する文字列" },
#   "戻り値": [],
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "text が 2 文字未満"
#   },
#   "補足": []
# }
def _validate_text(text):
    # 型を先に確かめる（bool や数値はここで拒否される）
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    # 2 文字の並びを作るには 2 文字以上が必要
    if len(text) < 2:
        raise ValueError("text は 2 文字以上である必要があります")


# {
#   "責務": { "_validate_char": "連語の 1 要素が 1 文字の str であることを検証する" },
#   "処理": [
#     "型が str でなければ TypeError にする",
#     "文字数が 1 でなければ ValueError にする"
#   ],
#   "引数": { "name": "エラーメッセージに出す引数名", "value": "検証する値" },
#   "戻り値": [],
#   "副作用": {},
#   "エラー": {
#     "TypeError": "value が str でない",
#     "ValueError": "value の文字数が 1 でない"
#   },
#   "補足": ["a と b は 1 文字ずつで指定する"]
# }
def _validate_char(name, value):
    # 型違いは TypeError
    if not isinstance(value, str):
        raise TypeError(f"{name} は str である必要があります")
    # 2-gram の 1 要素は 1 文字だけ
    if len(value) != 1:
        raise ValueError(f"{name} は 1 文字である必要があります")


# {
#   "責務": { "_validate_measure": "measure が対応する指標の名前であることを検証する" },
#   "処理": [
#     "型が str でなければ TypeError にする",
#     "_MEASURES に無ければ ValueError にする"
#   ],
#   "引数": { "measure": "検証する指標の名前" },
#   "戻り値": [],
#   "副作用": {},
#   "エラー": {
#     "TypeError": "measure が str でない",
#     "ValueError": "measure が未対応の名前"
#   },
#   "補足": []
# }
def _validate_measure(measure):
    if not isinstance(measure, str):
        raise TypeError("measure は str である必要があります")
    if measure not in _MEASURES:
        raise ValueError(
            "measure は 'pmi'・'chi_square'・'log_likelihood' のいずれかです"
        )


# {
#   "責務": { "_validate_min_count": "min_count が 1 以上の int であることを検証する" },
#   "処理": [
#     "型が int でない、または bool なら TypeError にする",
#     "1 未満なら ValueError にする"
#   ],
#   "引数": { "min_count": "検証する最小出現回数" },
#   "戻り値": [],
#   "副作用": {},
#   "エラー": {
#     "TypeError": "min_count が int でない、または bool",
#     "ValueError": "min_count が 1 未満"
#   },
#   "補足": []
# }
def _validate_min_count(min_count):
    # bool は int の下位型なので、先に明示的に拒否する
    if isinstance(min_count, bool) or not isinstance(min_count, int):
        raise TypeError("min_count は int である必要があります")
    if min_count < 1:
        raise ValueError("min_count は 1 以上である必要があります")


# {
#   "責務": { "_count": "文字と 2-gram の出現回数を 1 回の走査で数える" },
#   "処理": [
#     "1 文字単位の出現回数 uni を数える",
#     "2-gram の出現回数 bi を、隣り合う 2 文字の組で数える",
#     "先頭側の文字 first（最後の文字を除く）と後尾側の文字 second（先頭を除く）を数える"
#   ],
#   "引数": { "text": "数える文字列（2 文字以上であること）" },
#   "戻り値": {
#     "uni": "1 文字の出現回数の Counter",
#     "bi": "2-gram の出現回数の Counter（キーは 2 文字の tuple）",
#     "first": "2-gram の先頭文字の出現回数の Counter",
#     "second": "2-gram の末尾文字の出現回数の Counter"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "2-gram の総数 n は len(text) - 1 で、呼び出し側が求める",
#     "2 × 2 分割表の行和は first、列和は second から得る"
#   ]
# }
def _count(text):
    # 1 文字の出現回数
    uni = Counter(text)
    # 隣り合う 2 文字の組の出現回数（位置 i と i+1 の組）
    bi = Counter(zip(text, text[1:]))
    # 2-gram の先頭文字（最後の位置を除く）の出現回数
    first = Counter(text[:-1])
    # 2-gram の末尾文字（先頭の位置を除く）の出現回数
    second = Counter(text[1:])
    return uni, bi, first, second


# {
#   "責務": { "_table": "2 × 2 分割表の各項を、a と b の組について求める" },
#   "処理": [
#     "文字列全体の文字数 L と 2-gram の総数 n = L - 1 を求める",
#     "a と b の 1 文字の出現回数 ca・cb を求める",
#     "2-gram (a, b) の出現回数 o11 を求める",
#     "a で始まる 2-gram の数 row1 と、b で終わる 2-gram の数 col1 を求める"
#   ],
#   "引数": {
#     "counts": "_count が返す 4 つの Counter の tuple",
#     "length": "文字列の文字数 L",
#     "a": "1 文字目",
#     "b": "2 文字目"
#   },
#   "戻り値": {
#     "tuple": "(L, n, ca, cb, o11, row1, col1) の順の int の tuple"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": ["chi_square と log_likelihood はこの値から 2 × 2 分割表を組む"]
# }
def _table(counts, length, a, b):
    uni, bi, first, second = counts
    n = length - 1
    ca = uni[a]
    cb = uni[b]
    o11 = bi[(a, b)]
    row1 = first[a]
    col1 = second[b]
    return length, n, ca, cb, o11, row1, col1


# {
#   "責務": { "_pmi": "2 文字の並びの点ごとの相互情報量（底 2）を求める" },
#   "処理": [
#     "並び (a, b) の出現が 0 なら負の無限大を返す",
#     "P(ab) = o11 / n、P(a) = ca / L、P(b) = cb / L を求める",
#     "log2(P(ab) / (P(a) × P(b))) を計算する"
#   ],
#   "引数": {
#     "length": "文字列の文字数 L",
#     "n": "2-gram の総数",
#     "ca": "a の出現回数",
#     "cb": "b の出現回数",
#     "o11": "並び (a, b) の出現回数"
#   },
#   "戻り値": { "score": "PMI の値（float）。出現が無い並びは -inf" },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "Church と Hanks (1990) に従い、底は 2 とする",
#     "出現が 0 の並びは log(0) を避けるため -inf とする"
#   ]
# }
def _pmi(length, n, ca, cb, o11):
    # 並びが一度も現れない場合は対数が定義できないので -inf
    if o11 == 0:
        return float("-inf")
    # 確率の比を整数の積で作り、精度を保つ
    return math.log2(o11 * length * length / (n * ca * cb))


# {
#   "責務": { "_chi_square": "2 × 2 分割表のカイ二乗値を求める" },
#   "処理": [
#     "分割表の 4 つの項 o11・o12・o21・o22 を求める",
#     "周辺の和から分母 (行和 × 列和の積) を求める",
#     "分母が 0 なら 0.0 を返す",
#     "n × (o11 × o22 - o12 × o21)^2 / 分母 を返す"
#   ],
#   "引数": {
#     "n": "2-gram の総数",
#     "o11": "並び (a, b) の出現回数",
#     "row1": "a で始まる 2-gram の数",
#     "col1": "b で終わる 2-gram の数"
#   },
#   "戻り値": { "score": "カイ二乗値（float）" },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "分母が 0 になるのは a が常に先頭、または b が常に末尾にある場合で、関連を判定できないため 0.0 とする",
#     "Manning と Schütze の 2 × 2 分割表に基づく"
#   ]
# }
def _chi_square(n, o11, row1, col1):
    # 分割表の各項（a 始まりで b でないもの、b 終わりで a でないもの、どちらでもないもの）
    o12 = row1 - o11
    o21 = col1 - o11
    o22 = n - o11 - o12 - o21
    # 行和と列和の積。どれかが 0 なら関連を判定できない
    denom = row1 * col1 * (n - row1) * (n - col1)
    if denom == 0:
        return 0.0
    numer = o11 * o22 - o12 * o21
    return float(n * numer * numer) / denom


# {
#   "責務": { "_log_likelihood": "2 × 2 分割表の対数尤度比 G² を求める" },
#   "処理": [
#     "分割表の 4 つの項 o と、期待値 e = 行和 × 列和 / n を求める",
#     "o が 0 の項は寄与を 0 とする",
#     "2 × Σ o × ln(o / e) を返す"
#   ],
#   "引数": {
#     "n": "2-gram の総数",
#     "o11": "並び (a, b) の出現回数",
#     "row1": "a で始まる 2-gram の数",
#     "col1": "b で終わる 2-gram の数"
#   },
#   "戻り値": { "score": "対数尤度比 G²（float）" },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "Dunning (1993) の G² に従い、自然対数を使う",
#     "o が正の項では e も正になるため、対数の引数は常に正である"
#   ]
# }
def _log_likelihood(n, o11, row1, col1):
    # 分割表の 4 つの観測値
    observed = (
        o11,
        row1 - o11,
        col1 - o11,
        n - row1 - col1 + o11,
    )
    # 対応する 4 つの期待値（行和 × 列和 / n）
    expected = (
        row1 * col1 / n,
        row1 * (n - col1) / n,
        (n - row1) * col1 / n,
        (n - row1) * (n - col1) / n,
    )
    total = 0.0
    for o, e in zip(observed, expected):
        # o が 0 の項は x ln x の極限として 0 とする
        if o > 0:
            total += o * math.log(o / e)
    return 2.0 * total


# {
#   "責務": { "_score": "指標の名前に応じて 1 つの並びのスコアを求める" },
#   "処理": [
#     "table の値を取り出す",
#     "measure に応じて _pmi・_chi_square・_log_likelihood のいずれかを呼ぶ"
#   ],
#   "引数": {
#     "measure": "指標の名前（_MEASURES のいずれか）",
#     "table": "_table が返す (L, n, ca, cb, o11, row1, col1) の tuple"
#   },
#   "戻り値": { "score": "指標の値（float）" },
#   "副作用": {},
#   "エラー": {},
#   "補足": ["measure は呼び出し側で検証済みであること"]
# }
def _score(measure, table):
    length, n, ca, cb, o11, row1, col1 = table
    if measure == "pmi":
        return _pmi(length, n, ca, cb, o11)
    if measure == "chi_square":
        return _chi_square(n, o11, row1, col1)
    return _log_likelihood(n, o11, row1, col1)


# {
#   "責務": { "pmi": "文字 a と b の点ごとの相互情報量を、文字列内の出現から求める" },
#   "処理": [
#     "text と a・b を検証する",
#     "文字と 2-gram の出現回数を数える",
#     "PMI = log2(P(ab) / (P(a) × P(b))) を求める"
#   ],
#   "引数": {
#     "text": "対象の文字列（2 文字以上）",
#     "a": "1 文字目（1 文字の str）",
#     "b": "2 文字目（1 文字の str）"
#   },
#   "戻り値": { "score": "PMI の値（float、底 2）。並び (a, b) が無い場合は -inf" },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・a・b のいずれかが str でない",
#     "ValueError": "text が 2 文字未満、または a・b が 1 文字でない"
#   },
#   "補足": [
#     "P(ab) は 2-gram の総数 len(text) - 1 で割り、P(a) と P(b) は文字数 len(text) で割る",
#     "Church と Hanks (1990) に基づく"
#   ]
# }
def pmi(text, a, b):
    _validate_text(text)
    _validate_char("a", a)
    _validate_char("b", b)
    table = _table(_count(text), len(text), a, b)
    return float(_pmi(*table[:5]))


# {
#   "責務": { "chi_square": "文字 a と b の 2-gram について、2 × 2 分割表のカイ二乗値を求める" },
#   "処理": [
#     "text と a・b を検証する",
#     "文字と 2-gram の出現回数を数える",
#     "2 × 2 分割表を組み、カイ二乗値を求める"
#   ],
#   "引数": {
#     "text": "対象の文字列（2 文字以上）",
#     "a": "1 文字目（1 文字の str）",
#     "b": "2 文字目（1 文字の str）"
#   },
#   "戻り値": { "score": "カイ二乗値（float）" },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・a・b のいずれかが str でない",
#     "ValueError": "text が 2 文字未満、または a・b が 1 文字でない"
#   },
#   "補足": [
#     "分割表は 2-gram の総数 n を基準に、(a, b)・(a, 他)・(他, b)・(他, 他) の 4 項で組む",
#     "分母が 0 の場合は 0.0 を返す",
#     "Manning と Schütze の 2 × 2 分割表に基づく"
#   ]
# }
def chi_square(text, a, b):
    _validate_text(text)
    _validate_char("a", a)
    _validate_char("b", b)
    table = _table(_count(text), len(text), a, b)
    _, n, _, _, o11, row1, col1 = table
    return _chi_square(n, o11, row1, col1)


# {
#   "責務": { "log_likelihood": "文字 a と b の 2-gram について、対数尤度比 G² を求める" },
#   "処理": [
#     "text と a・b を検証する",
#     "文字と 2-gram の出現回数を数える",
#     "2 × 2 分割表を組み、G² を求める"
#   ],
#   "引数": {
#     "text": "対象の文字列（2 文字以上）",
#     "a": "1 文字目（1 文字の str）",
#     "b": "2 文字目（1 文字の str）"
#   },
#   "戻り値": { "score": "対数尤度比 G²（float）" },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・a・b のいずれかが str でない",
#     "ValueError": "text が 2 文字未満、または a・b が 1 文字でない"
#   },
#   "補足": [
#     "Dunning (1993) の G² に基づき、自然対数を使う",
#     "同じ分割表を使う chi_square より、出現が少ない並びでも値が安定しやすい"
#   ]
# }
def log_likelihood(text, a, b):
    _validate_text(text)
    _validate_char("a", a)
    _validate_char("b", b)
    table = _table(_count(text), len(text), a, b)
    _, n, _, _, o11, row1, col1 = table
    return _log_likelihood(n, o11, row1, col1)


# {
#   "責務": { "collocations": "文字列の 2-gram のうち、指標で強い順に並べた連語の一覧を返す" },
#   "処理": [
#     "text・measure・min_count を検証する",
#     "文字と 2-gram の出現回数を 1 回の走査で数える",
#     "出現回数が min_count 以上の 2-gram ごとにスコアを求める",
#     "スコアの降順、同点は 2-gram の辞書順で並べる"
#   ],
#   "引数": {
#     "text": "対象の文字列（2 文字以上）",
#     "measure": "'pmi'・'chi_square'・'log_likelihood' のいずれか（既定は 'pmi'）",
#     "min_count": "候補とする 2-gram の最小出現回数（1 以上の int、既定は 2）"
#   },
#   "戻り値": {
#     "list": "(2-gram の str, スコアの float) の tuple の list。スコアの高い順"
#   },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text が str でない、measure が str でない、min_count が int でない・bool",
#     "ValueError": "text が 2 文字未満、measure が未対応、min_count が 1 未満"
#   },
#   "補足": [
#     "同点を辞書順で決めるのは、結果の再現性を保つため",
#     "候補が無い場合は空の list を返す"
#   ]
# }
def collocations(text, measure="pmi", min_count=2):
    _validate_text(text)
    _validate_measure(measure)
    _validate_min_count(min_count)
    uni, bi, first, second = _count(text)
    length = len(text)
    results = []
    # 出現回数が min_count 以上の 2-gram だけを候補にする
    for (a, b), o11 in bi.items():
        if o11 < min_count:
            continue
        table = (
            length,
            length - 1,
            uni[a],
            uni[b],
            o11,
            first[a],
            second[b],
        )
        results.append((a + b, float(_score(measure, table)), a, b))
    # スコアの降順、同点は 2-gram の辞書順
    results.sort(key=lambda item: (-item[1], item[0]))
    return [(name, score) for name, score, _, _ in results]
