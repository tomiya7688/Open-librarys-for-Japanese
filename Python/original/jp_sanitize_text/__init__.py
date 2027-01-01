"""jp_sanitize_text の公開名を英語名で再公開するパッケージです。

完全な安全性は保証しません。
"""

from .jp_sanitize_text import strip_dangerous

# 外部に公開する名前の一覧
__all__ = ["strip_dangerous"]
