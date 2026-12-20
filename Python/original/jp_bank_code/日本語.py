"""jp_bank_code の日本語別名モジュール。

関数の本体は jp_bank_code.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_bank_code import (
    is_valid_bank_code,
    is_valid_branch_code,
    normalize_bank_code,
    normalize_branch_code,
)

# 金融機関コードを整える（normalize_bank_code と同じ関数）
金融機関コード整形 = normalize_bank_code

# 支店コードを整える（normalize_branch_code と同じ関数）
支店コード整形 = normalize_branch_code

# 金融機関コードの形式を検査する（is_valid_bank_code と同じ関数）
金融機関コード検査 = is_valid_bank_code

# 支店コードの形式を検査する（is_valid_branch_code と同じ関数）
支店コード検査 = is_valid_branch_code
