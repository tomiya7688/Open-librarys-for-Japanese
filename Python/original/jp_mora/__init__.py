"""jp_mora パッケージ。公開する関数を再輸出する。"""

from .jp_mora import is_mora_boundary, mora_count, split_mora

__all__ = ["split_mora", "mora_count", "is_mora_boundary"]
