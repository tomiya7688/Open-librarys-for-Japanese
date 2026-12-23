"""jp_minhash の日本語別名モジュール。

関数の本体は jp_minhash.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_minhash import estimate_jaccard, minhash_signature
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_minhash import estimate_jaccard, minhash_signature

# 文字列の MinHash 署名を返す（minhash_signature と同じ関数）
署名 = minhash_signature

# 2 つの署名から Jaccard 類似度を推定する（estimate_jaccard と同じ関数）
ジャッカード推定 = estimate_jaccard
