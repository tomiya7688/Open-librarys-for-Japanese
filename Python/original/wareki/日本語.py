"""wareki の日本語の別名を定義するモジュールです。

和暦に変換・西暦に変換・和暦を解析 は、それぞれ to_wareki・from_wareki・parse_wareki と同じ関数です。
設計書: docs/libraries/wareki.md
"""

# パッケージとして読み込まれた場合は相対インポート、直接読み込まれた場合は絶対インポートを使う
try:
    from .wareki import from_wareki, parse_wareki, to_wareki
except ImportError:
    from wareki import from_wareki, parse_wareki, to_wareki

# 日本語の別名（関数を代入する形）
和暦に変換 = to_wareki
西暦に変換 = from_wareki
和暦を解析 = parse_wareki
