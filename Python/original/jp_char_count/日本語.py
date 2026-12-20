"""jp_char_count の日本語別名モジュール。

関数の本体は jp_char_count.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_char_count import count_characters, count_width

# 文字数（count_characters と同じ関数）
文字数 = count_characters

# 幅別文字数（count_width と同じ関数）
幅別文字数 = count_width
