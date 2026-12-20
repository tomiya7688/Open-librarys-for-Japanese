"""jp_month_name の単体テスト（unittest）。

期待値は、設計書の規則（呼び名の対応表・季節の区切り・入力の検査）から手で決めた値だけを書く。
"""

import unittest

from jp_month_name import month_from_name, month_name_ja, season_of
import 日本語

# 1〜12 の月と呼び名の対応（テストの繰り返しに使う）
NAMES = {
    1: "睦月", 2: "如月", 3: "弥生", 4: "卯月", 5: "皐月", 6: "水無月",
    7: "文月", 8: "葉月", 9: "長月", 10: "神無月", 11: "霜月", 12: "師走",
}


class TestMonthNameJa(unittest.TestCase):
    """和風の呼び名（month_name_ja）を確かめるテスト。"""

    def test_each_month(self):
        # 1 から 12 までの全ての呼び名が対応表と一致する
        for month, name in NAMES.items():
            self.assertEqual(month_name_ja(month), name)

    def test_first_and_last(self):
        # 1 は睦月、12 は師走
        self.assertEqual(month_name_ja(1), "睦月")
        self.assertEqual(month_name_ja(12), "師走")

    def test_zero_and_thirteen_raise_value_error(self):
        # 範囲外の 0 と 13 は ValueError
        with self.assertRaises(ValueError):
            month_name_ja(0)
        with self.assertRaises(ValueError):
            month_name_ja(13)

    def test_bool_raises_type_error(self):
        # bool は int の一種だが、月としては受け付けない
        with self.assertRaises(TypeError):
            month_name_ja(True)
        with self.assertRaises(TypeError):
            month_name_ja(False)

    def test_non_int_raises_type_error(self):
        # 文字列や小数は TypeError
        with self.assertRaises(TypeError):
            month_name_ja("1")
        with self.assertRaises(TypeError):
            month_name_ja(1.0)


class TestMonthFromName(unittest.TestCase):
    """呼び名から月（month_from_name）を求めるテスト。"""

    def test_names_to_months(self):
        # 睦月は 1、師走は 12
        self.assertEqual(month_from_name("睦月"), 1)
        self.assertEqual(month_from_name("師走"), 12)

    def test_round_trip_twelve_name(self):
        # 12 の呼び名を往復すると 12 に戻る
        self.assertEqual(month_from_name(month_name_ja(12)), 12)

    def test_round_trip_all_months(self):
        # 全ての月で、呼び名から月に戻る
        for month in range(1, 13):
            self.assertEqual(month_from_name(month_name_ja(month)), month)

    def test_variant_kanji_raises_value_error(self):
        # 異体字の「彌生」は完全一致しないので ValueError
        with self.assertRaises(ValueError):
            month_from_name("彌生")

    def test_trailing_space_raises_value_error(self):
        # 前後の空白付きは完全一致しないので ValueError
        with self.assertRaises(ValueError):
            month_from_name("睦月 ")
        with self.assertRaises(ValueError):
            month_from_name(" 睦月")

    def test_unknown_name_raises_value_error(self):
        # 対応表にない文字列は ValueError
        with self.assertRaises(ValueError):
            month_from_name("")
        with self.assertRaises(ValueError):
            month_from_name("一月")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            month_from_name(1)
        with self.assertRaises(TypeError):
            month_from_name(None)


class TestSeasonOf(unittest.TestCase):
    """季節（season_of）を確かめるテスト。"""

    def test_examples(self):
        # 2 月は冬、3 月は春、6 月は夏、9 月は秋
        self.assertEqual(season_of(2), "冬")
        self.assertEqual(season_of(3), "春")
        self.assertEqual(season_of(6), "夏")
        self.assertEqual(season_of(9), "秋")

    def test_boundaries(self):
        # 季節の区切りの前後（5 月と 12 月、1 月）
        self.assertEqual(season_of(5), "春")
        self.assertEqual(season_of(8), "夏")
        self.assertEqual(season_of(11), "秋")
        self.assertEqual(season_of(12), "冬")
        self.assertEqual(season_of(1), "冬")

    def test_zero_and_thirteen_raise_value_error(self):
        # 範囲外の 0 と 13 は ValueError
        with self.assertRaises(ValueError):
            season_of(0)
        with self.assertRaises(ValueError):
            season_of(13)

    def test_bool_raises_type_error(self):
        # bool は TypeError
        with self.assertRaises(TypeError):
            season_of(True)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.和風月名, month_name_ja)
        self.assertIs(日本語.月名解析, month_from_name)
        self.assertIs(日本語.季節, season_of)

    def test_alias_call(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.和風月名(12), "師走")
        self.assertEqual(日本語.月名解析("睦月"), 1)
        self.assertEqual(日本語.季節(3), "春")


if __name__ == "__main__":
    unittest.main()
