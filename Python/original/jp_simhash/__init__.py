"""jp_simhash パッケージ。公開する関数を再輸出する。"""

from .jp_simhash import hamming_distance, is_near_duplicate, simhash

__all__ = ["simhash", "hamming_distance", "is_near_duplicate"]
