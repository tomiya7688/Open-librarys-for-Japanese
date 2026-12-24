# 文字 n-gram の Jaccard 距離を使い、DBSCAN で文書を群と雑音に分けるモジュール。
# 出典: Ester, Kriegel, Sander & Xu, "A Density-Based Algorithm for Discovering Clusters" (KDD 1996)
# 出典の手法の説明だけから自前で実装しており、既存の実装コードは参照していない。

from collections import deque

# 雑音（どの群にも属さない文書）を表す群番号
NOISE = -1


# {
#   "責務": { "_check_text_sequence": "documents が str の並びであることを検査し、文書のリストにする" },
#   "処理": [
#     "str と bytes は単独の文書として渡された誤りなので TypeError にする",
#     "反復できない値は TypeError にする",
#     "各要素が str かを確認する"
#   ],
#   "引数": { "documents": "文書の並び（str の反復可能オブジェクト）" },
#   "戻り値": { "items": "検査済みの文書のリスト" },
#   "エラー": {
#     "TypeError": "str や bytes を渡した、反復できない、または要素が str でない"
#   },
#   "補足": ["反復子を消費するため、呼び出し側は結果のリストを使う"]
# }
def _check_text_sequence(documents):
    # 単独の文字列は文書の並びではないので拒否する
    if isinstance(documents, (str, bytes)):
        raise TypeError("documents は文書のリストで渡してください（単独の str は不可）")
    # 反復できない値を拒否する
    try:
        items = list(documents)
    except TypeError:
        raise TypeError("documents は反復可能な文書のリストである必要があります") from None
    # 各要素が str か確かめる
    for index, item in enumerate(items):
        if not isinstance(item, str):
            raise TypeError(f"documents[{index}] は str である必要があります")
    return items


# {
#   "責務": { "_check_int": "値が bool を除く int で、下限以上か検査する" },
#   "処理": [
#     "bool を除外して int 型か確認する",
#     "下限より小さければ ValueError にする"
#   ],
#   "引数": {
#     "name": "エラーメッセージに使う引数名",
#     "value": "検査する値",
#     "minimum": "許す最小値"
#   },
#   "戻り値": { "value": "検査を通った値（そのまま返す）" },
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "minimum より小さい"
#   },
#   "補足": ["bool は int の派生型なので、明示的に除外する"]
# }
def _check_int(name, value, minimum):
    # bool は int の一種だが、引数としては誤りなので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    # 下限未満は範囲外なので拒否する
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります")
    return value


# {
#   "責務": { "_check_eps": "eps が 0.0 以上 1.0 以下の数値か検査し、float にする" },
#   "処理": [
#     "bool を除く int か float かを確認する",
#     "0.0 以上 1.0 以下でなければ ValueError にする（NaN も範囲外）",
#     "float にして返す"
#   ],
#   "引数": { "eps": "距離の上限となる閾値" },
#   "戻り値": { "eps": "検査済みの閾値（float）" },
#   "エラー": {
#     "TypeError": "数値でない、または bool である",
#     "ValueError": "0.0 未満、1.0 より大きい、または NaN"
#   }
# }
def _check_eps(eps):
    # 数値以外と bool を拒否する
    if isinstance(eps, bool) or not isinstance(eps, (int, float)):
        raise TypeError("eps は数値である必要があります")
    # NaN は比較が偽になるので、範囲判定の形で一緒に拒否する
    if not (0.0 <= eps <= 1.0):
        raise ValueError("eps は 0.0 以上 1.0 以下である必要があります")
    return float(eps)


# {
#   "責務": { "_ngram_set": "文字列を文字 n-gram の集合に変換する" },
#   "処理": [
#     "空文字なら空集合を返す",
#     "文字数が n より少なければ、文字列全体を 1 つの要素とした集合を返す",
#     "先頭から長さ n の部分文字列を集めて集合にする"
#   ],
#   "引数": {
#     "text": "変換する文字列",
#     "n": "n-gram の長さ（1 以上）"
#   },
#   "戻り値": { "grams": "n-gram の frozenset" },
#   "補足": [
#     "正規化（全角半角の統一や大文字小文字の変換）は行わない",
#     "同じ文字列からは常に同じ集合ができる"
#   ]
# }
def _ngram_set(text, n):
    # 空文字は要素を持たない
    if text == "":
        return frozenset()
    # 短すぎる文字列は、全体を 1 つの要素として扱う
    if len(text) < n:
        return frozenset([text])
    # 長さ n の部分文字列を集める
    return frozenset(text[i:i + n] for i in range(len(text) - n + 1))


# {
#   "責務": { "_jaccard_from_sets": "2 つの集合の Jaccard 距離を求める" },
#   "処理": [
#     "和集合が空なら、両方空なので距離 0.0 を返す",
#     "共通の要素数と和集合の要素数から 1 - 共通 / 和 を計算する"
#   ],
#   "引数": {
#     "a": "1 つ目の集合",
#     "b": "2 つ目の集合"
#   },
#   "戻り値": { "distance": "0.0 以上 1.0 以下の Jaccard 距離" }
# }
def _jaccard_from_sets(a, b):
    # 和集合の要素数を求める
    union = len(a | b)
    # 両方が空の場合は同じものとみなして距離 0.0 にする
    if union == 0:
        return 0.0
    # 共通の要素数を求めて距離を計算する
    intersection = len(a & b)
    return 1.0 - intersection / union


# {
#   "責務": { "dbscan": "文書の並びを DBSCAN で群と雑音に分け、各文書の群番号を返す" },
#   "処理": [
#     "documents と引数を検査する",
#     "各文書の文字 n-gram 集合を作る",
#     "全ペアの Jaccard 距離を求め、eps 以下の文書同士を近傍として記録する（自分自身を含む）",
#     "近傍の数が min_pts 以上の文書を核点とする",
#     "先頭から未処理の核点を見つけるたびに、新しい群番号を振り、密度到達できる文書を群に加える",
#     "どの核点からも到達できない文書は雑音（-1）にする"
#   ],
#   "引数": {
#     "documents": "文書の並び（str のリスト）",
#     "eps": "近傍とみなす Jaccard 距離の上限（0.0 以上 1.0 以下）",
#     "min_pts": "核点とするのに必要な近傍の数（自分自身を含む、1 以上）",
#     "n": "文字 n-gram の長さ（1 以上）"
#   },
#   "戻り値": {
#     "labels": "documents と同じ順序の群番号のリスト（0 から始まる連番。雑音は -1）"
#   },
#   "副作用": { "なし": "引数を変更せず、新しいリストを返す" },
#   "エラー": {
#     "TypeError": "documents が str や bytes、反復不可、要素が str でない、または数値の型が違う",
#     "ValueError": "eps が 0.0 から 1.0 の範囲外、min_pts または n が 1 未満"
#   },
#   "補足": [
#     "群番号は、先頭から見て最初に見つかった核点の順に 0 から振る",
#     "境界点（核点から到達できるが核点でない文書）は、最初に到達した群に属する",
#     "近傍の計算は全ペアを比べるため、文書数を N とすると時間と記憶がおおむね N の 2 乗に比例する",
#     "同じ入力なら同じ結果になる"
#   ]
# }
def dbscan(documents, eps=0.5, min_pts=2, n=2):
    # 引数を検査する
    items = _check_text_sequence(documents)
    eps = _check_eps(eps)
    min_pts = _check_int("min_pts", min_pts, 1)
    n = _check_int("n", n, 1)

    count = len(items)
    # 各文書の文字 n-gram 集合を先に作り、距離の計算で使い回す
    grams = [_ngram_set(text, n) for text in items]

    # 近傍を作る。各文書は自分自身を近傍に含む
    neighbors = [[i] for i in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            # 距離が eps 以下なら、互いに近傍とする
            if _jaccard_from_sets(grams[i], grams[j]) <= eps:
                neighbors[i].append(j)
                neighbors[j].append(i)
    # 近傍を番号順に並べ、結果が入力順だけで決まるようにする
    for members in neighbors:
        members.sort()

    # None は未処理、NOISE は雑音を表す
    labels = [None] * count
    cluster = 0
    for start in range(count):
        # 処理済みの文書は飛ばす
        if labels[start] is not None:
            continue
        # 核点でない文書は、今は雑音とする（後で境界点として群に加わることがある）
        if len(neighbors[start]) < min_pts:
            labels[start] = NOISE
            continue
        # 核点から新しい群を作り、密度到達できる文書を広げる
        labels[start] = cluster
        queue = deque(neighbors[start])
        while queue:
            j = queue.popleft()
            # 以前に雑音とした文書は、境界点として今の群に加える
            if labels[j] == NOISE:
                labels[j] = cluster
                continue
            # 既に群に属する文書は、最初に到達した群のままにする
            if labels[j] is not None:
                continue
            labels[j] = cluster
            # 核点なら、その近傍も調べる対象に加える
            if len(neighbors[j]) >= min_pts:
                queue.extend(neighbors[j])
        cluster += 1
    return labels


# {
#   "責務": { "jaccard_distance": "2 つの文字列の文字 n-gram 集合の Jaccard 距離を返す" },
#   "処理": [
#     "a と b が str かを確認する",
#     "n を検査する",
#     "a と b をそれぞれ文字 n-gram の集合にする",
#     "Jaccard 距離（1 - 共通 / 和）を計算して返す"
#   ],
#   "引数": {
#     "a": "1 つ目の文字列",
#     "b": "2 つ目の文字列",
#     "n": "文字 n-gram の長さ（1 以上）"
#   },
#   "戻り値": { "distance": "0.0 以上 1.0 以下の距離。両方が空なら 0.0" },
#   "エラー": {
#     "TypeError": "a または b が str でない、または n が int でない",
#     "ValueError": "n が 1 未満"
#   },
#   "補足": [
#     "同じ文字列同士は 0.0、共通の n-gram が無い場合は 1.0 になる",
#     "文字数が n より少ない文字列は、全体を 1 つの要素として比べる"
#   ]
# }
def jaccard_distance(a, b, n=2):
    # 文字列以外を拒否する
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("a と b は str である必要があります")
    n = _check_int("n", n, 1)
    return _jaccard_from_sets(_ngram_set(a, n), _ngram_set(b, n))
