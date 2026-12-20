"""jp_time_ja の単体テスト（unittest）。

期待値は、設計書の規則（午前0時・午後0時、分の省略、午前12時は 0 時、午後12時は 12 時）から手計算した値だけを書く。
"""

import unittest

from jp_time_ja import format_time_ja, parse_time_ja
import 日本語


class TestFormatTimeJa(unittest.TestCase):
    """format_time_ja（時刻表記）の変換を確かめるテスト。"""

    def test_midnight_and_noon(self):
        # 0 時は午前0時、12 時は午後0時（正午は午後0時）
        self.assertEqual(format_time_ja(0), "午前0時")
        self.assertEqual(format_time_ja(12), "午後0時")

    def test_afternoon_with_minutes(self):
        # 15 時 5 分は午後3時5分（分は 0 埋めしない）
        self.assertEqual(format_time_ja(15, 5), "午後3時5分")

    def test_morning_and_afternoon_boundaries(self):
        # 11 時は午前11時、13 時は午後1時、23 時 59 分は午後11時59分
        self.assertEqual(format_time_ja(11), "午前11時")
        self.assertEqual(format_time_ja(13), "午後1時")
        self.assertEqual(format_time_ja(23, 59), "午後11時59分")

    def test_minute_zero_is_omitted(self):
        # 分が 0 のときは「分」を省く
        self.assertEqual(format_time_ja(9, 0), "午前9時")
        self.assertEqual(format_time_ja(9), "午前9時")

    def test_minute_not_zero_padded(self):
        # 5 分は「5分」（05 分にしない）
        self.assertEqual(format_time_ja(9, 5), "午前9時5分")
        # 0 時 30 分は午前0時30分
        self.assertEqual(format_time_ja(0, 30), "午前0時30分")

    def test_type_error(self):
        # bool と int 以外は TypeError
        with self.assertRaises(TypeError):
            format_time_ja("1")
        with self.assertRaises(TypeError):
            format_time_ja(1.0)
        with self.assertRaises(TypeError):
            format_time_ja(True)
        with self.assertRaises(TypeError):
            format_time_ja(12, True)
        with self.assertRaises(TypeError):
            format_time_ja(12, 1.5)

    def test_value_error_out_of_range(self):
        # 時は 0〜23、分は 0〜59 の範囲外は ValueError
        with self.assertRaises(ValueError):
            format_time_ja(24)
        with self.assertRaises(ValueError):
            format_time_ja(-1)
        with self.assertRaises(ValueError):
            format_time_ja(0, 60)
        with self.assertRaises(ValueError):
            format_time_ja(0, -1)


class TestParseTimeJa(unittest.TestCase):
    """parse_time_ja（時刻解析）の変換を確かめるテスト。"""

    def test_afternoon_with_minutes(self):
        # 午後3時5分は 15 時 5 分
        self.assertEqual(parse_time_ja("午後3時5分"), (15, 5))

    def test_noon_and_midnight(self):
        # 午前12時は 0 時、午後12時は 12 時
        self.assertEqual(parse_time_ja("午前12時"), (0, 0))
        self.assertEqual(parse_time_ja("午後12時"), (12, 0))

    def test_zero_hour_forms(self):
        # 午前0時は 0 時、午後0時は 12 時
        self.assertEqual(parse_time_ja("午前0時"), (0, 0))
        self.assertEqual(parse_time_ja("午後0時"), (12, 0))

    def test_morning_and_afternoon(self):
        # 午前9時は 9 時、午後1時は 13 時、午後11時59分は 23 時 59 分
        self.assertEqual(parse_time_ja("午前9時"), (9, 0))
        self.assertEqual(parse_time_ja("午後1時"), (13, 0))
        self.assertEqual(parse_time_ja("午後11時59分"), (23, 59))

    def test_morning_with_minutes(self):
        # 午前11時59分は 11 時 59 分（午前は時をそのまま使う）
        self.assertEqual(parse_time_ja("午前11時59分"), (11, 59))

    def test_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            parse_time_ja(15)
        with self.assertRaises(TypeError):
            parse_time_ja(None)

    def test_missing_period_is_value_error(self):
        # 午前・午後が無い入力は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("3時5分")

    def test_missing_hour_mark_is_value_error(self):
        # 「時」が無い入力は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("午後3")
        with self.assertRaises(ValueError):
            parse_time_ja("午後3時5")

    def test_invalid_digits_are_value_error(self):
        # 全角数字・英字は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("午後３時")
        with self.assertRaises(ValueError):
            parse_time_ja("午後a時")
        # 時の 13 以上は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("午後13時")
        with self.assertRaises(ValueError):
            parse_time_ja("午前24時")
        # 分の 60 以上は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("午後3時60分")
        # 3 桁の数字は ValueError
        with self.assertRaises(ValueError):
            parse_time_ja("午後123時")

    def test_surrounding_text_is_value_error(self):
        # 前後に余分な文字があれば ValueError
        with self.assertRaises(ValueError):
            parse_time_ja(" 午後3時5分")
        with self.assertRaises(ValueError):
            parse_time_ja("午後3時5分です")


class TestRoundTrip(unittest.TestCase):
    """format_time_ja と parse_time_ja の往復変換を確かめるテスト。"""

    def test_round_trip_all_times(self):
        # 0〜23 時、0〜59 分の全組み合わせで元に戻る
        for hour in range(24):
            for minute in range(60):
                with self.subTest(hour=hour, minute=minute):
                    text = format_time_ja(hour, minute)
                    self.assertEqual(parse_time_ja(text), (hour, minute))


class TestAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数であることを確かめるテスト。"""

    def test_alias_is_same_function(self):
        # 時刻表記と時刻解析は英語名と同じ関数オブジェクト
        self.assertIs(日本語.時刻表記, format_time_ja)
        self.assertIs(日本語.時刻解析, parse_time_ja)


if __name__ == "__main__":
    unittest.main()
