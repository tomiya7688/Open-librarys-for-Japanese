"""jp_constellation の単体テスト（unittest）。

期待値は、設計書の区切りの表（牡羊座 3/21 から始まる 12 星座）から手で決めた値だけを書く。
"""

import dataclasses
import datetime
import unittest

from jp_constellation import Constellation, all_constellations, constellation, constellation_of
import 日本語

# 区切りの表の期待値（設計書の順。区切りの月日、日本語名、英語名）
EXPECTED_TABLE = (
    ((3, 21), "牡羊座", "Aries"),
    ((4, 20), "牡牛座", "Taurus"),
    ((5, 21), "双子座", "Gemini"),
    ((6, 22), "蟹座", "Cancer"),
    ((7, 23), "獅子座", "Leo"),
    ((8, 23), "乙女座", "Virgo"),
    ((9, 23), "天秤座", "Libra"),
    ((10, 23), "蠍座", "Scorpio"),
    ((11, 22), "射手座", "Sagittarius"),
    ((12, 22), "山羊座", "Capricorn"),
    ((1, 20), "水瓶座", "Aquarius"),
    ((2, 19), "魚座", "Pisces"),
)


class TestConstellation(unittest.TestCase):
    """月と日から星座を求める constellation のテスト。"""

    def test_each_boundary_day_is_new_sign(self):
        # 各星座の区切りの当日は、その星座になる（区切りの日は新しい星座）
        for start, name, english in EXPECTED_TABLE:
            with self.subTest(start=start):
                result = constellation(*start)
                self.assertEqual(result.name, name)
                self.assertEqual(result.english, english)
                self.assertEqual(result.start, start)

    def test_day_before_boundary_is_previous_sign(self):
        # 各区切りの前日は、前の星座のままになる
        # 3/20 は魚座、4/19 は牡羊座、5/20 は牡牛座 のように前の星座になる
        cases = (
            ((3, 20), "魚座"),
            ((4, 19), "牡羊座"),
            ((5, 20), "牡牛座"),
            ((6, 21), "双子座"),
            ((7, 22), "蟹座"),
            ((8, 22), "獅子座"),
            ((9, 22), "乙女座"),
            ((10, 22), "天秤座"),
            ((11, 21), "蠍座"),
            ((12, 21), "射手座"),
            ((1, 19), "山羊座"),
            ((2, 18), "水瓶座"),
        )
        for (month, day), name in cases:
            with self.subTest(month=month, day=day):
                self.assertEqual(constellation(month, day).name, name)

    def test_new_year_days_are_capricorn(self):
        # 1 月 1 日は山羊座（前年から続く星座）
        self.assertEqual(constellation(1, 1).name, "山羊座")
        # 12 月 31 日も山羊座（12/22 以降）
        self.assertEqual(constellation(12, 31).name, "山羊座")
        # 1 月 19 日までは山羊座
        self.assertEqual(constellation(1, 19).name, "山羊座")

    def test_leap_day_is_pisces(self):
        # 2 月 29 日は魚座として扱う
        result = constellation(2, 29)
        self.assertEqual(result.name, "魚座")
        self.assertEqual(result.english, "Pisces")
        # 2 月 28 日と 3 月 1 日も魚座
        self.assertEqual(constellation(2, 28).name, "魚座")
        self.assertEqual(constellation(3, 1).name, "魚座")

    def test_returns_constellation_instance(self):
        # 戻り値は Constellation のインスタンス
        self.assertIsInstance(constellation(7, 1), Constellation)

    def test_invalid_nonexistent_dates_raise_value_error(self):
        # 存在しない日付は ValueError
        for month, day in ((2, 30), (2, 31), (4, 31), (6, 31), (9, 31), (11, 31)):
            with self.subTest(month=month, day=day):
                with self.assertRaises(ValueError):
                    constellation(month, day)

    def test_out_of_range_values_raise_value_error(self):
        # 月が 1〜12 でない、日が 1〜31 でない場合は ValueError
        for month, day in ((0, 1), (13, 1), (-1, 1), (1, 0), (1, 32), (12, 40)):
            with self.subTest(month=month, day=day):
                with self.assertRaises(ValueError):
                    constellation(month, day)

    def test_non_int_raises_type_error(self):
        # int 以外は TypeError（bool を含む）
        cases = (
            ("3", 21),
            (3.0, 21),
            (None, 21),
            (True, 1),
            (1, True),
            (1, "1"),
            (1, 1.0),
        )
        for month, day in cases:
            with self.subTest(month=month, day=day):
                with self.assertRaises(TypeError):
                    constellation(month, day)


class TestConstellationOf(unittest.TestCase):
    """datetime.date から星座を求める constellation_of のテスト。"""

    def test_uses_month_and_day_only(self):
        # 年によらず、月と日で星座が決まる
        for year in (1900, 2000, 2024, 2100):
            with self.subTest(year=year):
                self.assertEqual(constellation_of(datetime.date(year, 3, 21)).name, "牡羊座")
                self.assertEqual(constellation_of(datetime.date(year, 3, 20)).name, "魚座")

    def test_leap_day_is_pisces(self):
        # うるう年の 2 月 29 日は魚座
        self.assertEqual(constellation_of(datetime.date(2024, 2, 29)).name, "魚座")

    def test_datetime_uses_date_part(self):
        # datetime.datetime は日付部分を使う（時刻は無視する）
        self.assertEqual(constellation_of(datetime.datetime(2000, 3, 21, 23, 59)).name, "牡羊座")
        self.assertEqual(constellation_of(datetime.datetime(2000, 3, 20, 0, 0)).name, "魚座")

    def test_non_date_raises_type_error(self):
        # date 以外は TypeError
        for value in ("2000-03-21", None, 321, (3, 21)):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    constellation_of(value)


class TestAllConstellations(unittest.TestCase):
    """全星座の一覧 all_constellations のテスト。"""

    def test_returns_twelve_items_in_table_order(self):
        # 12 件で、表の順に並ぶ
        result = all_constellations()
        self.assertEqual(len(result), 12)
        for item, (start, name, english) in zip(result, EXPECTED_TABLE):
            with self.subTest(name=name):
                self.assertEqual(item.start, start)
                self.assertEqual(item.name, name)
                self.assertEqual(item.english, english)

    def test_boundary_dates_are_unique(self):
        # 区切りの日付が重複しない
        starts = [item.start for item in all_constellations()]
        self.assertEqual(len(starts), len(set(starts)))

    def test_returns_new_list_each_time(self):
        # 毎回新しいリストを返し、変更しても表に影響しない
        first = all_constellations()
        first.clear()
        second = all_constellations()
        self.assertIsNot(first, second)
        self.assertEqual(len(second), 12)

    def test_constellation_is_frozen(self):
        # Constellation は不変（frozen の dataclass）
        item = all_constellations()[0]
        self.assertTrue(dataclasses.is_dataclass(item))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            item.name = "変更"


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）のテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は同じ関数オブジェクトを指す
        self.assertIs(日本語.星座, constellation)
        self.assertIs(日本語.生年月日の星座, constellation_of)
        self.assertIs(日本語.全星座, all_constellations)


if __name__ == "__main__":
    unittest.main()
