"""jp_mora の日本語別名モジュール。

関数の本体は jp_mora.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_mora import is_mora_boundary, mora_count, split_mora

# 拍に分ける（split_mora と同じ関数）
拍に分ける = split_mora

# 拍数（mora_count と同じ関数）
拍数 = mora_count

# 拍の切れ目（is_mora_boundary と同じ関数）
拍の切れ目 = is_mora_boundary
