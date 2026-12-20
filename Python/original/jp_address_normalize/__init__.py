"""jp_address_normalize パッケージ。公開する関数を再輸出する。"""

from .jp_address_normalize import normalize_address, split_block_number

__all__ = ["normalize_address", "split_block_number"]
