"""文字 n-gram の TF-IDF ベクトルと、コサイン類似度を計算する（標準ライブラリの math と collections のみ）。

形態素解析は使わず、隣接する n 文字をトークンにする。TF-IDF は Salton と Buckley（1988）の手法の説明から、対数の tf と idf = log(N / df) + 1 を自前で書いた。
"""

import math
from collections import Counter

# 文字 n-gram の既定の長さ（隣接する 2 文字）
_DEFAULT_N = 2


# {
#   "責務": {"_char_ngrams": "文字列を隣接する n 文字の並び（n-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして n 文字の部分文字列を取り出す",
#     "n より短い文字列では空の list を返す"
#   ],
#   "引数": {
#     "text": "n-gram に分ける文字列（str を前提とする）",
#     "n": "n-gram の長さ（1 以上の int を前提とする）"
#   },
#   "戻り値": {"grams": "n-gram の list（出現順・重複あり）"},
#   "補足": ["型と範囲の検査は呼び出し元の公開関数で行う"]
# }
def _char_ngrams(text, n):
    # n 文字の窓を 1 文字ずつずらして取り出す（長さが n より短いと range が空になる）
    return [text[i:i + n] for i in range(len(text) - n + 1)]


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
#   "責務": {"_check_n": "n-gram の長さが 1 以上の int であることを確かめる"},
#   "処理": [
#     "bool を含む int 以外なら TypeError を送出する",
#     "1 未満なら ValueError を送出する"
#   ],
#   "引数": {"n": "検査する n-gram の長さ"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "n が int でない（bool を含む）",
#     "ValueError": "n が 1 未満"
#   },
#   "補足": ["bool は int の部分類だが、フラグを長さとして渡した誤りを防ぐため拒否する"]
# }
def _check_n(n) -> None:
    # bool は int の部分類なので、明示的に拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int である必要があります")
    # 0 以下の長さでは n-gram が作れないので拒否する
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")


# {
#   "責務": {"_check_vector": "ベクトルが str を鍵、数値を値とする dict であることを確かめる"},
#   "処理": [
#     "vector が dict でなければ TypeError を送出する",
#     "鍵が str でない、または値が int か float（bool を除く）でなければ TypeError を送出する"
#   ],
#   "引数": {
#     "vector": "検査する重みのベクトル（dict）",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "dict でない、または鍵・値の型が仕様と違う"
#   },
#   "補足": ["空の dict は有効なベクトルとして扱う"]
# }
def _check_vector(vector, name) -> None:
    if not isinstance(vector, dict):
        raise TypeError(f"{name} は dict である必要があります")
    for term, weight in vector.items():
        if not isinstance(term, str):
            raise TypeError(f"{name} の鍵は str である必要があります")
        # bool は数値として扱わない
        if isinstance(weight, bool) or not isinstance(weight, (int, float)):
            raise TypeError(f"{name} の値は int または float である必要があります")


# {
#   "責務": {"tfidf_vectors": "文書ごとの文字 n-gram の TF-IDF 重みを計算する"},
#   "処理": [
#     "引数の型と範囲を確かめる",
#     "文書が空なら空の list を返す",
#     "各文書の n-gram の出現回数を数える",
#     "n-gram ごとの文書頻度 df を数える",
#     "tf = 1 + log(出現回数)、idf = log(N / df) + 1 の積を重みにする"
#   ],
#   "引数": {
#     "documents": "重みを求める文書（str の list）",
#     "n": "n-gram の長さ（1 以上、既定 2）"
#   },
#   "戻り値": {
#     "vectors": "文書の順番どおりに並んだ、n-gram から重みへの dict の list"
#   },
#   "エラー": {
#     "TypeError": "documents が list でない、要素が str でない、または n が int でない（bool を含む）",
#     "ValueError": "n が 1 未満"
#   },
#   "補足": [
#     "n より短い文書は空の dict になる",
#     "重みは正規化しない。長さの違いはコサイン類似度で吸収する"
#   ]
# }
def tfidf_vectors(documents, n=_DEFAULT_N):
    # 引数の型と範囲を先に確かめる
    _check_documents(documents)
    _check_n(n)

    n_docs = len(documents)
    # 文書が無いときは空の結果を返す
    if n_docs == 0:
        return []

    # 各文書の n-gram の出現回数（tf の元になる）
    doc_counts = [Counter(_char_ngrams(document, n)) for document in documents]

    # n-gram ごとに、n-gram を含む文書の数（df）を数える
    doc_freq = Counter()
    for counts in doc_counts:
        doc_freq.update(counts.keys())

    vectors = []
    for counts in doc_counts:
        vector = {}
        for term, raw_tf in counts.items():
            # 対数の tf（出現回数は 1 以上なので log の引数は正）
            tf = 1.0 + math.log(raw_tf)
            # idf は N / df が 1 以上なので常に 1 以上になる
            idf = math.log(n_docs / doc_freq[term]) + 1.0
            vector[term] = tf * idf
        vectors.append(vector)
    return vectors


# {
#   "責務": {"cosine_similarity": "2 つの重みのベクトルのコサイン類似度を計算する"},
#   "処理": [
#     "引数が dict であり、鍵と値の型が仕様どおりかを確かめる",
#     "どちらかが空なら 0.0 を返す",
#     "共通の鍵の積の和（内積）を求める",
#     "各ベクトルの長さ（ノルム）を求め、どちらかが 0 なら 0.0 を返す",
#     "内積をノルムの積で割り、0.0 以上 1.0 以下に収める"
#   ],
#   "引数": {
#     "u": "1 つ目の重みのベクトル（n-gram から重みへの dict）",
#     "v": "2 つ目の重みのベクトル（n-gram から重みへの dict）"
#   },
#   "戻り値": {
#     "similarity": "コサイン類似度（0.0 以上 1.0 以下の float）"
#   },
#   "エラー": {
#     "TypeError": "u または v が dict でない、または鍵・値の型が仕様と違う"
#   },
#   "補足": [
#     "tfidf_vectors の重みは非負のため、結果は 0.0 から 1.0 の範囲になる",
#     "浮動小数点の誤差で 1.0 を超えた値は 1.0 に丸める"
#   ]
# }
def cosine_similarity(u, v) -> float:
    # 引数の型と鍵・値の型を先に確かめる
    _check_vector(u, "u")
    _check_vector(v, "v")

    # どちらかが空なら共通の鍵がなく、類似度は 0.0 とする
    if not u or not v:
        return 0.0

    # 共通の鍵について重みの積を足す（内積）
    dot = 0.0
    for term, weight in u.items():
        if term in v:
            dot += weight * v[term]

    # 各ベクトルの長さ（ノルム）
    norm_u = math.sqrt(sum(weight * weight for weight in u.values()))
    norm_v = math.sqrt(sum(weight * weight for weight in v.values()))
    # 長さが 0 のベクトルは方向が定まらないので 0.0 とし、0 除算を避ける
    if norm_u == 0.0 or norm_v == 0.0:
        return 0.0

    similarity = dot / (norm_u * norm_v)
    # 浮動小数点の誤差で範囲外になった値を 0.0 以上 1.0 以下に丸める
    return float(max(0.0, min(1.0, similarity)))
