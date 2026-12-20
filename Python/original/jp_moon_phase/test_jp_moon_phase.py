"""jp_moon_phase の単体テスト（unittest）。

期待値は、設計書の規則（基準の新月 2000-01-06、朔望周期 29.530588853 日、月相名の区間の境目）から
手計算した値だけを書く。
"""

import datetime
import unittest

from jp_moon_phase import moon_age, moon_phase_name
import 日本語

# 朔望周期（テストの期待値を手計算で書くための定数）
PERIOD = 29.530588853


class TestMoonAge(unittest.TestCase):
    """月齢（moon_age）の計算を確かめるテスト。"""

    def test_base_new_moon_is_zero(self):
        # 基準の新月 2000-01-06 の経過日数は 0 日なので、月齢は 0
        self.assertAlmostEqual(moon_age(datetime.date(2000, 1, 6)), 0.0, places=9)

    def test_one_day_after_base(self):
        # 1 日後は経過日数 1 がそのまま月齢の 1.0（朔望周期より小さいので割り切れない）
        self.assertAlmostEqual(moon_age(datetime.date(2000, 1, 7)), 1.0, places=9)

    def test_29_days_after_base(self):
        # 2000-01-06 から 2000-02-04 は 29 日。29 は朔望周期（29.530588853）より小さいので 29.0
        self.assertAlmostEqual(moon_age(datetime.date(2000, 2, 4)), 29.0, places=9)

    def test_30_days_after_base_wraps_around(self):
        # 2000-01-06 から 2000-02-05 は 30 日。30 − 29.530588853 = 0.469411147
        self.assertAlmostEqual(moon_age(datetime.date(2000, 2, 5)), 0.469411147, places=9)

    def test_before_base_is_positive(self):
        # 2000-01-05 は基準の 1 日前（経過日数 −1）。 29.530588853 − 1 = 28.530588853
        self.assertAlmostEqual(moon_age(datetime.date(2000, 1, 5)), 28.530588853, places=9)
        # 2000-01-04 は基準の 2 日前（経過日数 −2）。 29.530588853 − 2 = 27.530588853
        self.assertAlmostEqual(moon_age(datetime.date(2000, 1, 4)), 27.530588853, places=9)
        # 1999-12-31 は基準の 6 日前（経過日数 −6）。 29.530588853 − 6 = 23.530588853
        self.assertAlmostEqual(moon_age(datetime.date(1999, 12, 31)), 23.530588853, places=9)

    def test_result_is_float_in_range(self):
        # 1990 年から 2030 年までの毎日について、結果が 0 以上 29.6 未満の float であることを確かめる
        day = datetime.date(1990, 1, 1)
        end = datetime.date(2030, 12, 31)
        while day <= end:
            age = moon_age(day)
            self.assertIsInstance(age, float)
            self.assertGreaterEqual(age, 0.0)
            self.assertLess(age, 29.6)
            self.assertLess(age, PERIOD)
            day += datetime.timedelta(days=1)

    def test_type_error_for_datetime(self):
        # datetime.datetime は datetime.date の子だが、受け付けないので TypeError
        with self.assertRaises(TypeError):
            moon_age(datetime.datetime(2000, 1, 6, 12, 0))

    def test_type_error_for_other_types(self):
        # 文字列・None・整数は日付ではないので TypeError
        for value in ("2000-01-06", None, 20000106):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    moon_age(value)


class TestMoonPhaseName(unittest.TestCase):
    """月相名（moon_phase_name）の判定を確かめるテスト。"""

    def test_name_at_nominal_points(self):
        # 0 付近は新月、7.4 付近は上弦、14.8 付近は満月、22.1 付近は下弦
        self.assertEqual(moon_phase_name(0), "新月")
        self.assertEqual(moon_phase_name(0.0), "新月")
        self.assertEqual(moon_phase_name(7.4), "上弦")
        self.assertEqual(moon_phase_name(14.8), "満月")
        self.assertEqual(moon_phase_name(22.1), "下弦")

    def test_new_moon_just_before_cycle_end(self):
        # 29.5 は次の新月の直前なので新月
        self.assertEqual(moon_phase_name(29.5), "新月")

    def test_boundary_new_to_first(self):
        # 境目は 3.7（中間の値）。3.7 未満は新月、3.7 からは上弦
        self.assertEqual(moon_phase_name(3.69), "新月")
        self.assertEqual(moon_phase_name(3.7), "上弦")

    def test_boundary_first_to_full(self):
        # 境目は 11.1（7.4 と 14.8 の中間）
        self.assertEqual(moon_phase_name(11.09), "上弦")
        self.assertEqual(moon_phase_name(11.1), "満月")

    def test_boundary_full_to_last(self):
        # 境目は 18.45（14.8 と 22.1 の中間）
        self.assertEqual(moon_phase_name(18.44), "満月")
        self.assertEqual(moon_phase_name(18.45), "下弦")

    def test_boundary_last_to_new(self):
        # 境目は (22.1 + 29.530588853) ÷ 2 = 25.8152944265 付近
        self.assertEqual(moon_phase_name(25.81), "下弦")
        self.assertEqual(moon_phase_name(25.82), "新月")

    def test_int_and_float_are_accepted(self):
        # 整数と float のどちらも数値として受け付ける
        self.assertEqual(moon_phase_name(15), "満月")
        self.assertEqual(moon_phase_name(15.0), "満月")

    def test_value_error_below_zero(self):
        # 0 未満は範囲外
        with self.assertRaises(ValueError):
            moon_phase_name(-0.001)

    def test_value_error_at_or_above_limit(self):
        # 29.6 以上は範囲外（29.6 ちょうども含む）
        with self.assertRaises(ValueError):
            moon_phase_name(29.6)
        with self.assertRaises(ValueError):
            moon_phase_name(30)

    def test_type_error_for_non_numbers(self):
        # 文字列・None・リストは数値ではないので TypeError
        for value in ("7.4", None, [7.4]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    moon_phase_name(value)

    def test_type_error_for_bool(self):
        # bool は int の一種だが、月齢としては受け付けない
        with self.assertRaises(TypeError):
            moon_phase_name(True)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 月齢は moon_age、月相名は moon_phase_name と同じ関数オブジェクト
        self.assertIs(日本語.月齢, moon_age)
        self.assertIs(日本語.月相名, moon_phase_name)


if __name__ == "__main__":
    unittest.main()
