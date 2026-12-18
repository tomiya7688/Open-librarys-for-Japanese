"""wareki の単体テストです。元号の境目・元年・「元」の入力・往復変換を確かめます。"""

import datetime
import unittest

from wareki import from_wareki, parse_wareki, to_wareki
import 日本語


D = datetime.date


class ToWarekiTest(unittest.TestCase):
    """to_wareki の境目と表記を確かめるテストです。"""

    def test_meiji_start_boundary(self):
        """明治の開始日（1868-01-01）は明治元年になる。"""
        self.assertEqual(to_wareki(D(1868, 1, 1)), "明治元年1月1日")

    def test_before_meiji_raises(self):
        """明治より前の日付はエラーになる。"""
        with self.assertRaises(ValueError):
            to_wareki(D(1867, 12, 31))

    def test_taisho_boundary(self):
        """大正の開始日の前日は明治45年、当日は大正元年になる。"""
        self.assertEqual(to_wareki(D(1912, 7, 29)), "明治45年7月29日")
        self.assertEqual(to_wareki(D(1912, 7, 30)), "大正元年7月30日")

    def test_showa_boundary(self):
        """昭和の開始日の前日は大正15年、当日は昭和元年になる。"""
        self.assertEqual(to_wareki(D(1926, 12, 24)), "大正15年12月24日")
        self.assertEqual(to_wareki(D(1926, 12, 25)), "昭和元年12月25日")

    def test_heisei_boundary(self):
        """平成の開始日の前日は昭和64年、当日は平成元年になる。"""
        self.assertEqual(to_wareki(D(1989, 1, 7)), "昭和64年1月7日")
        self.assertEqual(to_wareki(D(1989, 1, 8)), "平成元年1月8日")

    def test_reiwa_boundary(self):
        """令和の開始日の前日は平成31年、当日は令和元年になる。"""
        self.assertEqual(to_wareki(D(2019, 4, 30)), "平成31年4月30日")
        self.assertEqual(to_wareki(D(2019, 5, 1)), "令和元年5月1日")

    def test_reiwa_later_year(self):
        """令和の年は開始した年を1年目として数える。"""
        self.assertEqual(to_wareki(D(2026, 12, 18)), "令和8年12月18日")


class FromWarekiTest(unittest.TestCase):
    """from_wareki の変換と範囲の検査を確かめるテストです。"""

    def test_gannen_as_text_and_number(self):
        """「元」と 1 のどちらで入力しても同じ日付になる。"""
        self.assertEqual(from_wareki("令和", "元", 5, 1), D(2019, 5, 1))
        self.assertEqual(from_wareki("令和", 1, 5, 1), D(2019, 5, 1))

    def test_showa_64(self):
        """昭和64年1月7日は1989年1月7日になる。"""
        self.assertEqual(from_wareki("昭和", 64, 1, 7), D(1989, 1, 7))

    def test_out_of_range_raises(self):
        """前の元号の範囲に入る日付（平成元年1月7日）はエラーになる。"""
        with self.assertRaises(ValueError):
            from_wareki("平成", "元", 1, 7)

    def test_unknown_era_raises(self):
        """表に無い元号はエラーになる。"""
        with self.assertRaises(ValueError):
            from_wareki("未来", 1, 1, 1)

    def test_year_zero_raises(self):
        """元号の年が 0 以下はエラーになる。"""
        with self.assertRaises(ValueError):
            from_wareki("明治", 0, 1, 1)

    def test_invalid_date_raises(self):
        """存在しない日付（2月30日）はエラーになる。"""
        with self.assertRaises(ValueError):
            from_wareki("令和", 2, 2, 30)


class ParseWarekiTest(unittest.TestCase):
    """parse_wareki の解析を確かめるテストです。"""

    def test_parse_basic(self):
        """「令和5年3月1日」を解析できる。"""
        self.assertEqual(parse_wareki("令和5年3月1日"), D(2023, 3, 1))

    def test_parse_gannen(self):
        """「平成元年1月8日」の元年を解析できる。"""
        self.assertEqual(parse_wareki("平成元年1月8日"), D(1989, 1, 8))

    def test_parse_gannen_input_as_text(self):
        """入力の「元」を含む「令和元年5月1日」を解析できる。"""
        self.assertEqual(parse_wareki("令和元年5月1日"), D(2019, 5, 1))

    def test_parse_invalid_format_raises(self):
        """和暦の形式でない文字列はエラーになる。"""
        with self.assertRaises(ValueError):
            parse_wareki("2023年3月1日")

    def test_parse_out_of_range_raises(self):
        """元号の範囲外の文字列はエラーになる。"""
        with self.assertRaises(ValueError):
            parse_wareki("平成元年1月7日")


class RoundTripTest(unittest.TestCase):
    """西暦→和暦→西暦の往復変換を確かめるテストです。"""

    def test_round_trip_boundaries(self):
        """各元号の境目の前後で往復しても同じ日付に戻る。"""
        dates = [
            D(1868, 1, 1), D(1912, 7, 29), D(1912, 7, 30),
            D(1926, 12, 24), D(1926, 12, 25), D(1989, 1, 7), D(1989, 1, 8),
            D(2019, 4, 30), D(2019, 5, 1), D(2026, 12, 18),
        ]
        for value in dates:
            with self.subTest(date=value):
                self.assertEqual(parse_wareki(to_wareki(value)), value)

    def test_round_trip_components(self):
        """和暦の年・月・日を取り出して from_wareki に渡しても同じ日付に戻る。"""
        value = D(2019, 5, 1)
        text = to_wareki(value)
        # 「令和元年5月1日」を元号・年・月・日に分けて渡す
        era = text[:2]
        rest = text[2:]
        year_text, rest = rest.split("年", 1)
        month_text, day_text = rest.split("月", 1)
        day_text = day_text.rstrip("日")
        self.assertEqual(from_wareki(era, year_text, month_text, day_text), value)


class AliasTest(unittest.TestCase):
    """日本語の別名が公開関数と同じ関数であることを確かめるテストです。"""

    def test_aliases_are_same_functions(self):
        """和暦に変換・西暦に変換・和暦を解析は、それぞれ公開関数と同じ。"""
        self.assertIs(日本語.和暦に変換, to_wareki)
        self.assertIs(日本語.西暦に変換, from_wareki)
        self.assertIs(日本語.和暦を解析, parse_wareki)


if __name__ == "__main__":
    unittest.main()
