"""jp_fiscal_year の日本語別名モジュール。

関数の本体は jp_fiscal_year.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_fiscal_year import fiscal_label, fiscal_quarter, fiscal_range, fiscal_year

# 年度（fiscal_year と同じ関数）
年度 = fiscal_year

# 年度の範囲（fiscal_range と同じ関数）
年度の範囲 = fiscal_range

# 年度の四半期（fiscal_quarter と同じ関数）
年度の四半期 = fiscal_quarter

# 年度の表記（fiscal_label と同じ関数）
年度の表記 = fiscal_label
