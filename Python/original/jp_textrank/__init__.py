"""jp_textrank パッケージ。公開する関数を再輸出する。"""

from .jp_textrank import rank_ngrams, top_keywords

__all__ = ["rank_ngrams", "top_keywords"]
