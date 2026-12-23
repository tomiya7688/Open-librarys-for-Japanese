"""jp_lof パッケージ。公開する関数を再輸出する。"""

from .jp_lof import local_outlier_factor, outlier_indices

__all__ = ["local_outlier_factor", "outlier_indices"]
