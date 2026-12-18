"""jp_phone の日本語別名モジュール。

関数の本体は jp_phone.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_phone import (
    format_domestic,
    format_international,
    is_valid,
    normalize,
)

# 正規化（normalize と同じ関数）
正規化 = normalize

# 妥当か（is_valid と同じ関数）
妥当か = is_valid

# 国内表記（format_domestic と同じ関数）
国内表記 = format_domestic

# 国際表記（format_international と同じ関数）
国際表記 = format_international
