"""jp_tfidf の日本語別名モジュール。

関数の本体は jp_tfidf.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_tfidf import cosine_similarity, tfidf_vectors
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_tfidf import cosine_similarity, tfidf_vectors

# 文書ごとの TF-IDF ベクトル（tfidf_vectors と同じ関数）
TFIDFベクトル = tfidf_vectors

# 2 つのベクトルのコサイン類似度（cosine_similarity と同じ関数）
コサイン類似度 = cosine_similarity
