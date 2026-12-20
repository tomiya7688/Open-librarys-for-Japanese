"""jp_isbn の日本語別名モジュール。

関数の本体は jp_isbn.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_isbn import is_japanese_isbn, is_valid_isbn, isbn13_check_digit, to_isbn10, to_isbn13

# ISBN の検査（is_valid_isbn と同じ関数）
ISBN検査 = is_valid_isbn

# ISBN-13 の検査数字（isbn13_check_digit と同じ関数）
ISBN13検査数字 = isbn13_check_digit

# ISBN-10 を ISBN-13 に変換（to_isbn13 と同じ関数）
ISBN13化 = to_isbn13

# ISBN-13 を ISBN-10 に変換（to_isbn10 と同じ関数）
ISBN10化 = to_isbn10

# 日本の出版物の ISBN か（is_japanese_isbn と同じ関数）
日本のISBN = is_japanese_isbn
