"""jp_tax の日本語別名モジュール。

関数の本体は jp_tax.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_tax import tax_amount, with_tax, without_tax

# 税込額（with_tax と同じ関数）
税込額 = with_tax

# 税抜額（without_tax と同じ関数）
税抜額 = without_tax

# 消費税額（tax_amount と同じ関数）
消費税額 = tax_amount
