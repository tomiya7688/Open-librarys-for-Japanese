"""jp_holiday の日本語別名モジュール。

関数の本体は jp_holiday.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_holiday import holiday_name, holidays_in_year, is_holiday

# 祝日か（is_holiday と同じ関数）
祝日か = is_holiday

# 祝日名（holiday_name と同じ関数）
祝日名 = holiday_name

# 年の祝日一覧（holidays_in_year と同じ関数）
年の祝日一覧 = holidays_in_year
