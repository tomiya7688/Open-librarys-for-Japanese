"""jp_nmf パッケージ。公開する関数を再輸出する。"""

from .jp_nmf import nmf_error, nmf_factorize

__all__ = ["nmf_factorize", "nmf_error"]
