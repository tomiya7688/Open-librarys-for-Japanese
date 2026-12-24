# jp_jaro_winkler パッケージの公開窓口です。
# 英語名の関数をここから再公開します。日本語の別名は 日本語 モジュールにあります。

from .jp_jaro_winkler import jaro, jaro_winkler

__all__ = ["jaro", "jaro_winkler"]
