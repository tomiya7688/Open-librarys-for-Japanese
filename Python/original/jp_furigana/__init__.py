"""jp_furigana パッケージ。公開する関数を再輸出する。"""

from .jp_furigana import is_katakana_reading, to_hiragana, to_katakana

__all__ = ["is_katakana_reading", "to_katakana", "to_hiragana"]
