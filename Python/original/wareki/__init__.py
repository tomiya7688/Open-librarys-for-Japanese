"""西暦と和暦（元号）を相互に変換する wareki パッケージです。

公開する関数は to_wareki・from_wareki・parse_wareki です。
日本語の別名は 日本語 モジュールにあります。
設計書: docs/libraries/wareki.md
"""

from .wareki import from_wareki, parse_wareki, to_wareki

__all__ = ["to_wareki", "from_wareki", "parse_wareki"]
