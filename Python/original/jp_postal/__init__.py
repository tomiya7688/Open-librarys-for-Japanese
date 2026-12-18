"""jp_postal パッケージ。公開する関数を再輸出する。"""

from .jp_postal import (
    format_postal,
    is_valid,
    normalize,
)

__all__ = [
    "normalize",
    "is_valid",
    "format_postal",
]
