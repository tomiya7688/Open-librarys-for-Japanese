"""jp_tax パッケージ。公開する関数を再輸出する。"""

from .jp_tax import tax_amount, with_tax, without_tax

__all__ = ["with_tax", "without_tax", "tax_amount"]
