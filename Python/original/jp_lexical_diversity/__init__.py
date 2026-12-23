"""jp_lexical_diversity パッケージ。公開する関数を再輸出する。"""

from .jp_lexical_diversity import type_token_ratio, yule_k, simpson_d

__all__ = ["type_token_ratio", "yule_k", "simpson_d"]
