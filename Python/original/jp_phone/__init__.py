"""jp_phone パッケージ。公開する関数を再輸出する。"""

from .jp_phone import (
    format_domestic,
    format_international,
    is_valid,
    normalize,
)

__all__ = [
    "normalize",
    "is_valid",
    "format_domestic",
    "format_international",
]
