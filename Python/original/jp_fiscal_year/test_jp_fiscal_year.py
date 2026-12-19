"""jp_fiscal_year の単体テスト（unittest）。

期待値は、設計書の規則（4 月始まり・四半期の区切り・1900〜2099 の範囲）から手で求めた値だけを書く。
"""

import datetime
import unittest

from jp_fiscal_year import fiscal_label, fiscal_quarter, fiscal_range, fiscal_year
import 日本語

# 日付を短く書くための別名
D = datetime.date


class TestFiscalYear(unittest.TestCase):
    """年度（fiscal_year）の計算を確かめるテスト。"""

    def test_boundary_march_31_and_april_1(self):
        # 3 月 31 日は前の年度、4 月 1 日から新しい年度になる
        self.assertEqual(fiscal_year(D(2026, 3, 31)), 2025)
        self.assertEqual(fiscal_year(D(2026, 4, 1)), 2026)

    def test_january_belongs_to_previous_year(self):
        # 1 月から 3 月は前年度に属する
        self.assertEqual(fiscal_year(D(2026, 1, 1)), 2025)
        self.assertEqual(fiscal_year(D(2026, 1, 31)), 2025)
        self.assertEqual(fiscal_year(D(2026, 2, 28)), 2025)

    def test_december_belongs_to_same_year(self):
        # 12 月は同じ年の年度に属する
        self.assertEqual(fiscal_year(D(2026, 12, 31)), 2026)

    def test_every_month_of_one_year(self):
        # 2026 年の各月の年度（1〜3 月は 2025、4 月以降は 2026）
        expected = {1: 2025, 2: 2025, 3: 2025, 4: 2026, 5: 2026, 6: 2026,
                    7: 2026, 8: 2026, 9: 2026, 10: 2026, 11: 2026, 12: 2026}
        for month, year in expected.items():
            with self.subTest(month=month):
                self.assertEqual(fiscal_year(D(2026, month, 15)), year)

    def test_datetime_uses_date_part_only(self):
        # datetime は時刻を捨てて日付部分だけを使う
        self.assertEqual(fiscal_year(datetime.datetime(2026, 3, 31, 23, 59, 59)), 2025)
        self.assertEqual(fiscal_year(datetime.datetime(2026, 4, 1, 0, 0, 0)), 2026)

    def test_string_is_type_error(self):
        # 文字列は受け付けない
        with self.assertRaises(TypeError):
            fiscal_year("2026-04-01")

    def test_none_and_int_are_type_error(self):
        # None や整数も受け付けない
        with self.assertRaises(TypeError):
            fiscal_year(None)
        with self.assertRaises(TypeError):
            fiscal_year(2026)

    def test_out_of_range_is_value_error(self):
        # 求めた年度が 1900 未満なら ValueError（1900 年 3 月 31 日は 1899 年度）
        with self.assertRaises(ValueError):
            fiscal_year(D(1900, 3, 31))
        # 求めた年度が 2100 以上なら ValueError（2100 年 4 月 1 日は 2100 年度）
        with self.assertRaises(ValueError):
            fiscal_year(D(2100, 4, 1))

    def test_range_edges_are_accepted(self):
        # 範囲の両端は受け付ける（1900 年 4 月 1 日は 1900 年度、2100 年 3 月 31 日は 2099 年度）
        self.assertEqual(fiscal_year(D(1900, 4, 1)), 1900)
        self.assertEqual(fiscal_year(D(2100, 3, 31)), 2099)


class TestFiscalRange(unittest.TestCase):
    """年度の範囲（fiscal_range）を確かめるテスト。"""

    def test_range_of_2026(self):
        # 2026 年度は 2026 年 4 月 1 日から 2027 年 3 月 31 日まで
        self.assertEqual(fiscal_range(2026), (D(2026, 4, 1), D(2027, 3, 31)))

    def test_range_edges_years(self):
        # 範囲の両端の年度
        self.assertEqual(fiscal_range(1900), (D(1900, 4, 1), D(1901, 3, 31)))
        self.assertEqual(fiscal_range(2099), (D(2099, 4, 1), D(2100, 3, 31)))

    def test_end_is_march_31_of_next_year(self):
        # 終了日は翌年の 3 月 31 日
        for year in (1950, 2000, 2026):
            with self.subTest(year=year):
                start, end = fiscal_range(year)
                self.assertEqual(start, D(year, 4, 1))
                self.assertEqual(end, D(year + 1, 3, 31))

    def test_leap_day_2028_is_in_fiscal_2027(self):
        # 2028 年 2 月 29 日は 2027 年度（2027 年 4 月〜2028 年 3 月）に含まれる
        start, end = fiscal_range(2027)
        self.assertTrue(start <= D(2028, 2, 29) <= end)
        # 2027 年度は 366 日（うるう日を含む）
        self.assertEqual((end - start).days + 1, 366)

    def test_fiscal_2028_has_365_days(self):
        # 2028 年度（2028 年 4 月〜2029 年 3 月）はうるう日を含まないので 365 日
        start, end = fiscal_range(2028)
        self.assertEqual((end - start).days + 1, 365)

    def test_range_round_trip_with_fiscal_year(self):
        # 開始日と終了日は、どちらも同じ年度に属する。終了日の翌日は次の年度になる
        for year in (1900, 2026, 2099):
            with self.subTest(year=year):
                start, end = fiscal_range(year)
                self.assertEqual(fiscal_year(start), year)
                self.assertEqual(fiscal_year(end), year)
                if year < 2099:
                    self.assertEqual(fiscal_year(end + datetime.timedelta(days=1)), year + 1)

    def test_bool_is_type_error(self):
        # bool は int の一種だが、年度としては TypeError
        with self.assertRaises(TypeError):
            fiscal_range(True)
        with self.assertRaises(TypeError):
            fiscal_range(False)

    def test_string_and_float_are_type_error(self):
        # 文字列・小数・None は TypeError
        with self.assertRaises(TypeError):
            fiscal_range("2026")
        with self.assertRaises(TypeError):
            fiscal_range(2026.0)
        with self.assertRaises(TypeError):
            fiscal_range(None)

    def test_out_of_range_is_value_error(self):
        # 1900 未満・2099 より大きい年は ValueError
        with self.assertRaises(ValueError):
            fiscal_range(1899)
        with self.assertRaises(ValueError):
            fiscal_range(2100)


class TestFiscalQuarter(unittest.TestCase):
    """年度の四半期（fiscal_quarter）を確かめるテスト。"""

    def test_quarter_boundaries(self):
        # 四半期の境目（6/30・7/1・9/30・10/1・3/31・4/1）
        self.assertEqual(fiscal_quarter(D(2026, 6, 30)), 1)
        self.assertEqual(fiscal_quarter(D(2026, 7, 1)), 2)
        self.assertEqual(fiscal_quarter(D(2026, 9, 30)), 2)
        self.assertEqual(fiscal_quarter(D(2026, 10, 1)), 3)
        self.assertEqual(fiscal_quarter(D(2026, 3, 31)), 4)
        self.assertEqual(fiscal_quarter(D(2026, 4, 1)), 1)

    def test_every_month(self):
        # 各月の四半期（4〜6 月が 1、7〜9 月が 2、10〜12 月が 3、1〜3 月が 4）
        expected = {1: 4, 2: 4, 3: 4, 4: 1, 5: 1, 6: 1,
                    7: 2, 8: 2, 9: 2, 10: 3, 11: 3, 12: 3}
        for month, quarter in expected.items():
            with self.subTest(month=month):
                self.assertEqual(fiscal_quarter(D(2026, month, 1)), quarter)

    def test_datetime_uses_date_part_only(self):
        # datetime は日付部分だけを使う
        self.assertEqual(fiscal_quarter(datetime.datetime(2026, 6, 30, 12, 0)), 1)
        self.assertEqual(fiscal_quarter(datetime.datetime(2026, 7, 1, 0, 0)), 2)

    def test_string_is_type_error(self):
        # 文字列は受け付けない
        with self.assertRaises(TypeError):
            fiscal_quarter("2026-07-01")


class TestFiscalLabel(unittest.TestCase):
    """年度の表記（fiscal_label）を確かめるテスト。"""

    def test_label_boundary(self):
        # 3 月 31 日は前年度、4 月 1 日は新しい年度の表記になる
        self.assertEqual(fiscal_label(D(2026, 3, 31)), "2025年度")
        self.assertEqual(fiscal_label(D(2026, 4, 1)), "2026年度")

    def test_label_january(self):
        # 1 月は前年度の表記になる
        self.assertEqual(fiscal_label(D(2026, 1, 15)), "2025年度")

    def test_label_datetime(self):
        # datetime は日付部分だけを使う
        self.assertEqual(fiscal_label(datetime.datetime(2026, 4, 1, 9, 30)), "2026年度")

    def test_label_string_is_type_error(self):
        # 文字列は受け付けない
        with self.assertRaises(TypeError):
            fiscal_label("2026-04-01")

    def test_label_out_of_range_is_value_error(self):
        # 求めた年度が範囲外なら ValueError
        with self.assertRaises(ValueError):
            fiscal_label(D(2100, 4, 1))


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 日本語の別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.年度, fiscal_year)
        self.assertIs(日本語.年度の範囲, fiscal_range)
        self.assertIs(日本語.年度の四半期, fiscal_quarter)
        self.assertIs(日本語.年度の表記, fiscal_label)

    def test_alias_results(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.年度(D(2026, 3, 31)), 2025)
        self.assertEqual(日本語.年度の範囲(2026), (D(2026, 4, 1), D(2027, 3, 31)))
        self.assertEqual(日本語.年度の四半期(D(2026, 7, 1)), 2)
        self.assertEqual(日本語.年度の表記(D(2026, 4, 1)), "2026年度")


if __name__ == "__main__":
    unittest.main()
