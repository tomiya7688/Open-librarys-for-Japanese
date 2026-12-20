"""jp_seasonal_greeting の単体テスト（unittest）。

期待値は、設計書の対応表（1〜12 月の時候の挨拶）をそのまま書いた値だけを使う。
"""

import unittest

from jp_seasonal_greeting import seasonal_greeting
import 日本語

# 設計書の対応表（月, 期待する挨拶）
TABLE = (
    (1, "新春の候"),
    (2, "晩冬の候"),
    (3, "早春の候"),
    (4, "陽春の候"),
    (5, "新緑の候"),
    (6, "梅雨の候"),
    (7, "盛夏の候"),
    (8, "残暑の候"),
    (9, "初秋の候"),
    (10, "秋冷の候"),
    (11, "晩秋の候"),
    (12, "寒冷の候"),
)


class TestSeasonalGreeting(unittest.TestCase):
    """seasonal_greeting の値と検査を確かめるテスト。"""

    def test_month_1_is_shinshun(self):
        # 1 月は「新春の候」
        self.assertEqual(seasonal_greeting(1), "新春の候")

    def test_month_12_is_kanrei(self):
        # 12 月は「寒冷の候」
        self.assertEqual(seasonal_greeting(12), "寒冷の候")

    def test_all_months_match_table(self):
        # 全 12 月が対応表のとおりになる
        for month, expected in TABLE:
            with self.subTest(month=month):
                self.assertEqual(seasonal_greeting(month), expected)

    def test_zero_is_value_error(self):
        # 0 は範囲外なので ValueError
        with self.assertRaises(ValueError):
            seasonal_greeting(0)

    def test_thirteen_is_value_error(self):
        # 13 は範囲外なので ValueError
        with self.assertRaises(ValueError):
            seasonal_greeting(13)

    def test_negative_is_value_error(self):
        # 負の値も範囲外なので ValueError
        with self.assertRaises(ValueError):
            seasonal_greeting(-1)

    def test_bool_is_type_error(self):
        # bool は int の一種だが、月としては TypeError
        with self.assertRaises(TypeError):
            seasonal_greeting(True)
        with self.assertRaises(TypeError):
            seasonal_greeting(False)

    def test_string_is_type_error(self):
        # 文字列は TypeError（"1" は数字の文字列でも受け付けない）
        with self.assertRaises(TypeError):
            seasonal_greeting("1")

    def test_float_is_type_error(self):
        # 小数は int でないので TypeError
        with self.assertRaises(TypeError):
            seasonal_greeting(1.0)

    def test_none_is_type_error(self):
        # None は TypeError
        with self.assertRaises(TypeError):
            seasonal_greeting(None)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名（時候の挨拶）の確認。"""

    def test_alias_is_same_function(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.時候の挨拶, seasonal_greeting)

    def test_alias_returns_same_value(self):
        # 別名で呼んでも対応表のとおりの値になる
        for month, expected in TABLE:
            with self.subTest(month=month):
                self.assertEqual(日本語.時候の挨拶(month), expected)


if __name__ == "__main__":
    unittest.main()
