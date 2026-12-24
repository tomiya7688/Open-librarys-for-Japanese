"""検索結果の順位の質を nDCG で測るライブラリです。標準ライブラリ math のみを使用します。"""

import math


# {
#   "責務": "関連度の列が nDCG の入力として正しいかを検査する",
#   "処理": "列が空でないこと、全要素が bool でない有限の 0 以上の実数であることを確かめ、float のリストに変換して返す",
#   "引数": {"relevances": "関連度の列（順位順、反復可能）"},
#   "戻り値": "float のリスト",
#   "エラー": {"ValueError": "空の列、負の値、非有限の値", "TypeError": "数値でない値、bool の値"},
#   "補足": "内部用の関数です。"
# }
def _validate_relevances(relevances):
    # 反復可能かどうかを確かめる。文字列は数値の列ではないので除外する。
    if isinstance(relevances, (str, bytes)):
        raise TypeError("relevances は数値の列である必要があります")
    try:
        values = list(relevances)
    except TypeError:
        raise TypeError("relevances は反復可能な列である必要があります")

    if len(values) == 0:
        raise ValueError("relevances は空にできません")

    result = []
    for value in values:
        # bool は int の一種だが、関連度としては意味を持たないので拒否する。
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("relevances の要素は実数である必要があります")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("relevances の要素は有限の値である必要があります")
        if number < 0.0:
            raise ValueError("relevances の要素は 0 以上である必要があります")
        result.append(number)
    return result


# {
#   "責務": "打ち切り位置 k が 1 以上の int であることを検査する",
#   "処理": "bool でない int であり、1 以上であることを確かめる",
#   "引数": {"k": "打ち切り位置"},
#   "戻り値": "なし（不正なら例外を送出する）",
#   "エラー": {"TypeError": "int でない値、bool の値", "ValueError": "1 未満の値"},
#   "補足": "内部用の関数です。k が列長を超えることは許容します。"
# }
def _validate_k(k):
    # bool は int のサブクラスなので、先に拒否する。
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k は int である必要があります")
    if k < 1:
        raise ValueError("k は 1 以上である必要があります")


# {
#   "責務": "順位順の関連度の列から、先頭 k 件の DCG を求める",
#   "処理": "i 番目（1 始まり）の関連度を log2(i + 1) で割って合計する。k が列長を超える場合は列全体を使う",
#   "引数": {
#     "values": "検査済みの関連度の列（float のリスト）",
#     "k": "打ち切り位置（1 以上の int）"
#   },
#   "戻り値": "DCG の値（float）",
#   "エラー": "なし（入力は呼び出し元で検査済みとする）",
#   "補足": "内部用の関数です。"
# }
def _dcg(values, k):
    total = 0.0
    # 先頭から min(k, 列長) 件までを足す。
    for index, relevance in enumerate(values[:k], start=1):
        total += relevance / math.log2(index + 1)
    return total


# {
#   "責務": "関連度の列（順位順）と打ち切り位置 k から nDCG を求める",
#   "処理": "与えられた順位の DCG を、関連度を降順に並べ替えた理想順位の DCG で割る。理想 DCG が 0 なら 0.0 を返す",
#   "引数": {
#     "relevances": "関連度の列（順位順）。各要素は 0 以上の有限の実数",
#     "k": "打ち切り位置。1 以上の int。列長を超える場合は列全体で計算する"
#   },
#   "戻り値": "nDCG（float）。0.0 以上 1.0 以下",
#   "エラー": {
#     "ValueError": "relevances が空、負または非有限の要素を含む、k が 1 未満",
#     "TypeError": "relevances が数値の列でない、要素が実数でない、k が int でない、k が bool"
#   },
#   "補足": "浮動小数点の誤差で 1.0 をわずかに超えた場合は 1.0 に丸めます。"
# }
def ndcg_at_k(relevances, k):
    values = _validate_relevances(relevances)
    _validate_k(k)

    # 理想順位は関連度を降順に並べた列で作る。
    ideal_values = sorted(values, reverse=True)
    ideal = _dcg(ideal_values, k)

    # 理想 DCG が 0（全部 0）のときは比を取らず 0.0 とする。
    if ideal == 0.0:
        return 0.0

    score = _dcg(values, k) / ideal
    # 浮動小数点の誤差で範囲をわずかに外れても 0 以上 1 以下に収める。
    return min(1.0, max(0.0, score))
