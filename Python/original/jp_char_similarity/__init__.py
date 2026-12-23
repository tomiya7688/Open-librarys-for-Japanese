"""jp_char_similarity パッケージ。公開する関数を再輸出する。"""

from .jp_char_similarity import bigrams, dice_similarity

__all__ = ["bigrams", "dice_similarity"]
