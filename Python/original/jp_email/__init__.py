"""jp_email パッケージ。公開する関数を再輸出する。"""

from .jp_email import is_valid_email, normalize_email

__all__ = ["is_valid_email", "normalize_email"]
