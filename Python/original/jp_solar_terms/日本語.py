"""jp_solar_terms の日本語別名モジュール。

関数の本体は jp_solar_terms.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_solar_terms import find_solar_term_date, solar_longitude, solar_term_name

# 太陽黄経（solar_longitude と同じ関数）
太陽黄経 = solar_longitude

# 節気日時（find_solar_term_date と同じ関数）
節気日時 = find_solar_term_date

# 節気名（solar_term_name と同じ関数）
節気名 = solar_term_name
