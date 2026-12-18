"""corp_number の日本語別名モジュール。

関数の本体は corp_number.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from corp_number import check_digit, is_valid, normalize

# 検査数字を計算する（check_digit と同じ関数）
検査数字 = check_digit

# 13 桁の法人番号として妥当かを返す（is_valid と同じ関数）
妥当か = is_valid

# 入力を数字だけの文字列にする（normalize と同じ関数）
正規化 = normalize
