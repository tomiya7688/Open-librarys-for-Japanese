"""corp_number パッケージ。公開する関数を再輸出する。"""

from .corp_number import check_digit, is_valid, normalize

__all__ = ["check_digit", "is_valid", "normalize"]
