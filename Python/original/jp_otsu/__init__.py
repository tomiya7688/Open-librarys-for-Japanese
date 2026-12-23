"""jp_otsu パッケージ。公開する関数を再輸出する。"""

from .jp_otsu import otsu_threshold, split_by_otsu

__all__ = ["otsu_threshold", "split_by_otsu"]
