"""jp_bm25 の日本語別名モジュール。

関数の本体は jp_bm25.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_bm25 import bm25_scores, rank_documents
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_bm25 import bm25_scores, rank_documents

# 文書ごとの BM25 スコアを返す（bm25_scores と同じ関数）
BM25スコア = bm25_scores

# スコアの高い順に (文書の番号, スコア) を返す（rank_documents と同じ関数）
文書順位 = rank_documents
