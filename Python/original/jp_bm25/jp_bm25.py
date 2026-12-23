"""文字 2-gram を単位にした BM25 検索スコアを計算する（標準ライブラリの math と collections のみ）。

形態素解析は使わず、隣接する 2 文字をトークンにする。式は Robertson と Zaragoza（2009）の BM25 を自前で書く。
"""

import math
from collections import Counter

# 文字 2-gram の長さ（隣接する 2 文字）
_NGRAM_SIZE = 2


# {
#   "責務": {"_bigrams": "文字列を隣接する 2 文字の並び（2-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして 2 文字の部分文字列を取り出す",
#     "1 文字以下の文字列では空の list を返す"
#   ],
#   "引数": {"text": "2-gram に分ける文字列（str を前提とする）"},
#   "戻り値": {"grams": "2-gram の list（出現順・重複あり）"},
#   "補足": ["型の検査は呼び出し元の公開関数で行う"]
# }
def _bigrams(text):
    # 2 文字の窓を 1 文字ずつずらして取り出す（長さ 1 以下なら range が空になる）
    return [text[i:i + _NGRAM_SIZE] for i in range(len(text) - _NGRAM_SIZE + 1)]


# {
#   "責務": {"_idf": "2-gram の逆文書頻度（IDF）を計算する"},
#   "処理": [
#     "Robertson-Sparck Jones の形 ln((N - n + 0.5) / (n + 0.5) + 1) を計算する",
#     "+1 を含むため、n が N と等しくても値は正になる"
#   ],
#   "引数": {
#     "n_docs": "文書の総数 N",
#     "df": "2-gram を含む文書の数 n"
#   },
#   "戻り値": {"idf": "IDF の値（正の float）"},
#   "補足": ["df は 0 以上 n_docs 以下を前提とする"]
# }
def _idf(n_docs, df):
    # 分子と分母の 0.5 は、頻度 0 や全文書に含まれる場合でも割り算が安定するための補正
    return math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)


# {
#   "責務": {"_check_query": "問い合わせが str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"query": "検査する問い合わせ"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "query が str でない"},
#   "補足": ["bool は str ではないため、ここでも弾かれる"]
# }
def _check_query(query) -> None:
    # str 以外（None や bytes を含む）は受け付けない
    if not isinstance(query, str):
        raise TypeError("query は str である必要があります")


# {
#   "責務": {"_check_documents": "documents が str の list であることを確かめる"},
#   "処理": [
#     "documents が list でなければ TypeError を送出する",
#     "要素に str でないものがあれば TypeError を送出する"
#   ],
#   "引数": {"documents": "検査する文書の list"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "list でない、または要素に str でないものがある"
#   },
#   "補足": ["空の list は有効な入力として扱う"]
# }
def _check_documents(documents) -> None:
    # tuple などの list 以外は受け付けない
    if not isinstance(documents, list):
        raise TypeError("documents は list である必要があります")
    # 1 つでも str 以外が混ざっていれば拒否する
    for document in documents:
        if not isinstance(document, str):
            raise TypeError("documents の要素は str である必要があります")


# {
#   "責務": {"_check_k1_b": "k1 と b の型と範囲を確かめる"},
#   "処理": [
#     "k1 と b が int か float（bool を除く）でなければ TypeError を送出する",
#     "k1 が有限で 0 以上でなければ ValueError を送出する",
#     "b が有限で 0.0 以上 1.0 以下でなければ ValueError を送出する"
#   ],
#   "引数": {
#     "k1": "用語頻度の飽和を決める値",
#     "b": "文書長による正規化の強さ"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "k1 または b が数値でない（bool を含む）",
#     "ValueError": "k1 が負、b が 0 から 1 の範囲外、または NaN・無限大"
#   },
#   "補足": ["NaN は比較が偽になるため、有限かどうかを明示的に確かめる"]
# }
def _check_k1_b(k1, b) -> None:
    # bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する
    for name, value in (("k1", k1), ("b", b)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は int または float である必要があります")
    # k1 は有限で 0 以上（NaN や無限大は計算結果が壊れるため拒否する）
    if not (math.isfinite(k1) and k1 >= 0):
        raise ValueError("k1 は 0 以上の有限な数である必要があります")
    # b は有限で 0.0 以上 1.0 以下
    if not (math.isfinite(b) and 0.0 <= b <= 1.0):
        raise ValueError("b は 0.0 以上 1.0 以下である必要があります")


# {
#   "責務": {"bm25_scores": "文書ごとの BM25 スコアを計算する"},
#   "処理": [
#     "引数の型と範囲を確かめる",
#     "文書が空なら空の list を返す",
#     "問い合わせを 2-gram に分け、重複を除く",
#     "2-gram が無い問い合わせなら、全文書のスコアを 0.0 にする",
#     "各文書の 2-gram 数と平均文書長を求める",
#     "2-gram ごとの文書頻度から IDF を求める",
#     "問い合わせの各 2-gram について BM25 の式で寄与を足す"
#   ],
#   "引数": {
#     "query": "検索する問い合わせ（str）",
#     "documents": "検索対象の文書（str の list）",
#     "k1": "用語頻度の飽和を決める値（0 以上、既定 1.5）",
#     "b": "文書長による正規化の強さ（0.0 以上 1.0 以下、既定 0.75）"
#   },
#   "戻り値": {
#     "scores": "文書の順番どおりに並んだスコアの list[float]"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "k1 または b が範囲外"
#   },
#   "補足": [
#     "平均文書長が 0 のときは 1.0 として扱い、0 除算を避ける",
#     "IDF は +1 を含む形のため、全文書に含まれても正の値になる"
#   ]
# }
def bm25_scores(query, documents, k1=1.5, b=0.75):
    # 引数の型と範囲を先に確かめる
    _check_query(query)
    _check_documents(documents)
    _check_k1_b(k1, b)

    n_docs = len(documents)
    # 文書が無いときは空の結果を返す
    if n_docs == 0:
        return []

    # 問い合わせの 2-gram（同じ 2-gram は 1 回だけ数える）
    query_terms = list(dict.fromkeys(_bigrams(query)))
    # 2-gram が無い問い合わせは、どの文書も一致しないので全文書 0.0 にする
    if not query_terms:
        return [0.0] * n_docs

    # 各文書の 2-gram の出現回数
    doc_counts = [Counter(_bigrams(document)) for document in documents]
    # 各文書の長さ（2-gram の総数）
    doc_lengths = [sum(counts.values()) for counts in doc_counts]
    # 平均文書長。全文書が 2-gram を持たない場合は 0 除算を避けて 1.0 にする
    avgdl = sum(doc_lengths) / n_docs
    if avgdl == 0:
        avgdl = 1.0

    # 2-gram ごとに、2-gram を含む文書の数（文書頻度）を数える
    doc_freq = Counter()
    for counts in doc_counts:
        doc_freq.update(counts.keys())

    scores = []
    for counts, dl in zip(doc_counts, doc_lengths):
        # 文書長による正規化項（BM25 の K に相当）
        norm = k1 * (1.0 - b + b * dl / avgdl)
        score = 0.0
        for term in query_terms:
            tf = counts.get(term, 0)
            # 文書に含まれない 2-gram は寄与が 0 なので飛ばす
            if tf == 0:
                continue
            idf = _idf(n_docs, doc_freq[term])
            # BM25 の式: IDF * tf * (k1 + 1) / (tf + K)
            score += idf * tf * (k1 + 1.0) / (tf + norm)
        scores.append(float(score))
    return scores


# {
#   "責務": {"rank_documents": "文書をスコアの高い順に並べる"},
#   "処理": [
#     "bm25_scores で各文書のスコアを求める",
#     "スコアの降順に並べ、同点は文書の番号（0 始まり）が小さい方を先にする",
#     "(文書の番号, スコア) の list にする"
#   ],
#   "引数": {
#     "query": "検索する問い合わせ（str）",
#     "documents": "検索対象の文書（str の list）",
#     "k1": "用語頻度の飽和を決める値（0 以上、既定 1.5）",
#     "b": "文書長による正規化の強さ（0.0 以上 1.0 以下、既定 0.75）"
#   },
#   "戻り値": {
#     "ranking": "(文書の番号, スコア) の list。順位の高い順"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "k1 または b が範囲外"
#   },
#   "補足": ["空の documents には空の list を返す"]
# }
def rank_documents(query, documents, k1=1.5, b=0.75):
    # 各文書のスコアを求める（型と範囲の検査もここで行われる）
    scores = bm25_scores(query, documents, k1=k1, b=b)
    # スコアの高い順、同点なら番号の小さい順に並べる
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    return [(i, scores[i]) for i in order]
