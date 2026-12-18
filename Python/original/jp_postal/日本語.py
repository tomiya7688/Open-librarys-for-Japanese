"""jp_postal の日本語別名モジュール。

関数の本体は jp_postal.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_postal import (
    format_postal,
    is_valid,
    normalize,
)

# 郵便番号を正規化（normalize と同じ関数）
正規化 = normalize

# 郵便番号として妥当か（is_valid と同じ関数）
妥当か = is_valid

# 郵便番号を「123-4567」の形にする（format_postal と同じ関数）
郵便番号表記 = format_postal
