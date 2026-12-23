"""jp_textrank の日本語別名モジュール。

関数の本体は jp_textrank.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_textrank import rank_ngrams, top_keywords
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_textrank import rank_ngrams, top_keywords

# n-gram の TextRank 順位（rank_ngrams と同じ関数）
文字n_gram順位 = rank_ngrams

# 上位 k 件のキーワード（top_keywords と同じ関数）
上位_キーワード = top_keywords
