"""jp_counter の日本語別名モジュール。

関数の本体は jp_counter.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_counter import counter_for, format_count

# 助数詞（counter_for と同じ関数）
助数詞 = counter_for

# 数量表記（format_count と同じ関数）
数量表記 = format_count
