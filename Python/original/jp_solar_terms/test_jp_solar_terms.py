"""jp_solar_terms の単体テスト（unittest）。

期待値は、設計書の規則（節気名の表、0 以上 360 未満、年と度の範囲）と、
二十四節気の日付の目安（春分・夏至の日付）から書く。
太陽黄経の式は日単位の目安なので、日付は範囲で確かめる。
"""

import datetime
import unittest

from jp_solar_terms import find_solar_term_date, solar_longitude, solar_term_name
import 日本語

# 設計書の節気名の表（24 件）
EXPECTED_NAMES = {
    0: "春分", 15: "清明", 30: "穀雨", 45: "立夏", 60: "小満", 75: "芒種",
    90: "夏至", 105: "小暑", 120: "大暑", 135: "立秋", 150: "処暑", 165: "白露",
    180: "秋分", 195: "寒露", 210: "霜降", 225: "立冬", 240: "小雪", 255: "大雪",
    270: "冬至", 285: "小寒", 300: "大寒", 315: "立春", 330: "雨水", 345: "啓蟄",
}


def circular_distance(a, b):
    """
    {
      "責務": "2 つの角度（度）の円周上の差を返す（テスト用）",
      "処理": "差を 360 で割った余りから、近い方の距離を求める",
      "引数": {"a": "角度（度）", "b": "角度（度）"},
      "戻り値": "0 以上 180 以下の距離（度）",
      "例外": "なし"
    }
    """
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


class TestSolarLongitude(unittest.TestCase):
    """太陽黄経（solar_longitude）を確かめるテスト。"""

    def test_range_is_0_to_360(self):
        """複数の日時で、結果が 0 以上 360 未満の float であることを確かめる。"""
        start = datetime.datetime(1900, 1, 1)
        for i in range(0, 200 * 365, 37):
            value = solar_longitude(start + datetime.timedelta(days=i))
            self.assertIsInstance(value, float)
            self.assertGreaterEqual(value, 0.0)
            self.assertLess(value, 360.0)

    def test_aware_datetime_is_converted_to_utc(self):
        """aware な datetime が UTC に換算され、同じ瞬間の naive な UTC と同じ黄経になることを確かめる。"""
        jst = datetime.timezone(datetime.timedelta(hours=9))
        aware = datetime.datetime(2000, 3, 20, 16, 35, tzinfo=jst)  # UTC 07:35
        naive = datetime.datetime(2000, 3, 20, 7, 35)
        self.assertAlmostEqual(solar_longitude(aware), solar_longitude(naive), places=9)

    def test_naive_is_treated_as_utc(self):
        """naive な datetime が UTC とみなされることを、UTC の aware と比べて確かめる。"""
        naive = datetime.datetime(2000, 6, 21, 1, 48)
        utc = naive.replace(tzinfo=datetime.timezone.utc)
        self.assertAlmostEqual(solar_longitude(naive), solar_longitude(utc), places=9)

    def test_meeus_example_1992_10_13(self):
        """Meeus の低精度の式の例（1992-10-13 0h）の見かけの黄経（約 199.906 度）に近いことを確かめる。"""
        value = solar_longitude(datetime.datetime(1992, 10, 13, 0, 0))
        self.assertAlmostEqual(value, 199.906, delta=0.02)

    def test_rejects_non_datetime(self):
        """datetime 以外の値（文字列・date）が TypeError になることを確かめる。"""
        with self.assertRaises(TypeError):
            solar_longitude("2000-03-20")
        with self.assertRaises(TypeError):
            solar_longitude(datetime.date(2000, 3, 20))
        with self.assertRaises(TypeError):
            solar_longitude(None)


class TestFindSolarTermDate(unittest.TestCase):
    """節気日時（find_solar_term_date）を確かめるテスト。"""

    def test_vernal_equinox_2000_in_range(self):
        """2000 年の春分（度 0）が 3 月 19 日から 21 日の間になることを確かめる。"""
        dt = find_solar_term_date(2000, 0)
        self.assertGreaterEqual(dt.date(), datetime.date(2000, 3, 19))
        self.assertLessEqual(dt.date(), datetime.date(2000, 3, 21))

    def test_summer_solstice_2000_in_range(self):
        """2000 年の夏至（度 90）が 6 月 20 日から 22 日の間になることを確かめる。"""
        dt = find_solar_term_date(2000, 90)
        self.assertGreaterEqual(dt.date(), datetime.date(2000, 6, 20))
        self.assertLessEqual(dt.date(), datetime.date(2000, 6, 22))

    def test_equinox_longitude_is_near_zero(self):
        """春分の日時で、太陽黄経が 0 に近い（円周上の差が 1 度未満）ことを確かめる。"""
        dt = find_solar_term_date(2000, 0)
        self.assertLess(circular_distance(solar_longitude(dt), 0.0), 1.0)

    def test_returns_naive_utc_datetime_with_second_precision(self):
        """戻り値が naive な datetime で、秒未満を持たないことを確かめる。"""
        dt = find_solar_term_date(2000, 0)
        self.assertIsInstance(dt, datetime.datetime)
        self.assertIsNone(dt.tzinfo)
        self.assertEqual(dt.microsecond, 0)

    def test_all_terms_fall_in_the_year_and_increase(self):
        """2000 年の 24 節気が、春分（0）から順に年内で増えていく日時になることを確かめる。"""
        dates = [find_solar_term_date(2000, d) for d in range(0, 360, 15)]
        for dt in dates:
            self.assertEqual(dt.year, 2000)
        # 春分から次の春分までの順に並ぶので、0 度の日時を起点にずらして比べる
        equinox = dates[0]
        offsets = [(dt - equinox).total_seconds() % (365.25 * 86400) for dt in dates]
        self.assertEqual(offsets, sorted(offsets))

    def test_every_degree_is_found(self):
        """すべての度（0〜345、15 刻み）で日時が返ることを確かめる。"""
        for degree in range(0, 360, 15):
            dt = find_solar_term_date(2000, degree)
            self.assertIsInstance(dt, datetime.datetime)
            self.assertLess(circular_distance(solar_longitude(dt), float(degree)), 1.0)

    def test_year_boundaries(self):
        """年の範囲の両端（1900 と 2100）で値が返ることを確かめる。"""
        self.assertEqual(find_solar_term_date(1900, 0).year, 1900)
        self.assertEqual(find_solar_term_date(2100, 0).year, 2100)

    def test_year_out_of_range_raises_value_error(self):
        """年が 1900 未満・2100 より大きいと ValueError になることを確かめる。"""
        with self.assertRaises(ValueError):
            find_solar_term_date(1899, 0)
        with self.assertRaises(ValueError):
            find_solar_term_date(2101, 0)

    def test_degree_out_of_range_raises_value_error(self):
        """度が 15 の倍数でない・0 未満・345 より大きいと ValueError になることを確かめる。"""
        for degree in (-15, 7, 350, 360, 1):
            with self.assertRaises(ValueError):
                find_solar_term_date(2000, degree)

    def test_type_errors(self):
        """年や度が int でない（文字列・float・bool）と TypeError になることを確かめる。"""
        with self.assertRaises(TypeError):
            find_solar_term_date("2000", 0)
        with self.assertRaises(TypeError):
            find_solar_term_date(2000.0, 0)
        with self.assertRaises(TypeError):
            find_solar_term_date(2000, 15.0)
        with self.assertRaises(TypeError):
            find_solar_term_date(True, 0)
        with self.assertRaises(TypeError):
            find_solar_term_date(2000, "15")


class TestSolarTermName(unittest.TestCase):
    """節気名（solar_term_name）を確かめるテスト。"""

    def test_table_has_24_entries_and_all_match(self):
        """節気名の表が 24 件すべて設計書どおりであることを確かめる。"""
        self.assertEqual(len(EXPECTED_NAMES), 24)
        for degree, name in EXPECTED_NAMES.items():
            self.assertEqual(solar_term_name(degree), name, msg=f"degree={degree}")

    def test_out_of_range_raises_value_error(self):
        """0 未満・345 より大きい・15 の倍数でない度が ValueError になることを確かめる。"""
        for degree in (-15, 7, 346, 360, 375):
            with self.assertRaises(ValueError):
                solar_term_name(degree)

    def test_type_errors(self):
        """度が int でない（float・文字列・bool）と TypeError になることを確かめる。"""
        with self.assertRaises(TypeError):
            solar_term_name(15.0)
        with self.assertRaises(TypeError):
            solar_term_name("15")
        with self.assertRaises(TypeError):
            solar_term_name(False)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数オブジェクトであることを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        """太陽黄経・節気日時・節気名が、それぞれ英語名と同じ関数であることを確かめる。"""
        self.assertIs(日本語.太陽黄経, solar_longitude)
        self.assertIs(日本語.節気日時, find_solar_term_date)
        self.assertIs(日本語.節気名, solar_term_name)

    def test_alias_call_works(self):
        """日本語の別名で呼び出しても結果が同じであることを確かめる。"""
        self.assertEqual(日本語.節気名(0), "春分")
        self.assertEqual(日本語.節気日時(2000, 0), find_solar_term_date(2000, 0))


if __name__ == "__main__":
    unittest.main()
