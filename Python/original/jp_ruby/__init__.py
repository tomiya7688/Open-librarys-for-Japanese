"""jp_ruby パッケージ。公開する関数を再輸出する。"""

from .jp_ruby import escape, ruby, ruby_text

__all__ = ["ruby", "ruby_text", "escape"]
