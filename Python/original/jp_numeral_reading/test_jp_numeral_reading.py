"""jp_numeral_reading の単体テスト（unittest）。

期待値は、設計書の読みの規則（数字の読み・千百十の表・単位・1 の省略）から手計算した値だけを書く。
"""

import unittest

from jp_numeral_reading import reading_of
import 日本語


class TestBasicReadings(unittest.TestCase):
    """基本の読み（0・1・10・100・1000・10000・10^8・10^12 − 1）を確かめるテスト。"""

    def test_zero(self):
        # 0 は「ぜろ」
        self.assertEqual(reading_of(0), "ぜろ")

    def test_one(self):
        # 1 の位の 1 は「いち」
        self.assertEqual(reading_of(1), "いち")

    def test_ten(self):
        # 10 は「じゅう」（十の位の 1 は省く）
        self.assertEqual(reading_of(10), "じゅう")

    def test_hundred(self):
        # 100 は「ひゃく」（百の位の 1 は省く）
        self.assertEqual(reading_of(100), "ひゃく")

    def test_thousand(self):
        # 1000 は「せん」（千の位の 1 は省く）
        self.assertEqual(reading_of(1000), "せん")

    def test_ten_thousand(self):
        # 10000 は「いちまん」（万の単位で値が 1 のときも「いち」を付ける）
        self.assertEqual(reading_of(10000), "いちまん")

    def test_hundred_million(self):
        # 10^8 は「いちおく」（億の単位で値が 1 のときも「いち」を付ける）
        self.assertEqual(reading_of(10**8), "いちおく")

    def test_largest_valid(self):
        # 10^12 − 1 = 999999999999。億の区切り 9999・万の区切り 9999・1 の位の区切り 9999 を順に読む
        self.assertEqual(
            reading_of(10**12 - 1),
            "きゅうせんきゅうひゃくきゅうじゅうきゅうおく"
            "きゅうせんきゅうひゃくきゅうじゅうきゅうまん"
            "きゅうせんきゅうひゃくきゅうじゅうきゅう",
        )


class TestOmittedOne(unittest.TestCase):
    """千・百・十の 1 の省略と、1 の位の 1 の読みを確かめるテスト。"""

    def test_one_thousand_omitted(self):
        # 1000 は「せん」、1100 は「せんひゃく」、1110 は「せんひゃくじゅう」（千・百・十の 1 を省く）
        self.assertEqual(reading_of(1000), "せん")
        self.assertEqual(reading_of(1100), "せんひゃく")
        self.assertEqual(reading_of(1110), "せんひゃくじゅう")

    def test_ones_one_is_read(self):
        # 1111 は「せんひゃくじゅういち」（1 の位の 1 は「いち」と読む）
        self.assertEqual(reading_of(1111), "せんひゃくじゅういち")

    def test_one_at_ones_only(self):
        # 1 の位だけの 1 は「いち」
        self.assertEqual(reading_of(1), "いち")
        # 11 は「じゅういち」、21 は「にじゅういち」
        self.assertEqual(reading_of(11), "じゅういち")
        self.assertEqual(reading_of(21), "にじゅういち")

    def test_one_hundred_and_one(self):
        # 101 は「ひゃくいち」（百の位の 1 は省き、1 の位の 1 は読む）
        self.assertEqual(reading_of(101), "ひゃくいち")

    def test_one_thousand_and_one(self):
        # 1001 は「せんいち」
        self.assertEqual(reading_of(1001), "せんいち")


class TestSoundChanges(unittest.TestCase):
    """千・百の促音（さんぜん・はっせん・さんびゃく・ろっぴゃく・はっぴゃく）を確かめるテスト。"""

    def test_thousands_readings(self):
        # 千の位: 2 にせん、3 さんぜん、4 よんせん、8 はっせん
        self.assertEqual(reading_of(2000), "にせん")
        self.assertEqual(reading_of(3000), "さんぜん")
        self.assertEqual(reading_of(4000), "よんせん")
        self.assertEqual(reading_of(8000), "はっせん")

    def test_hundreds_readings(self):
        # 百の位: 2 にひゃく、3 さんびゃく、6 ろっぴゃく、8 はっぴゃく
        self.assertEqual(reading_of(200), "にひゃく")
        self.assertEqual(reading_of(300), "さんびゃく")
        self.assertEqual(reading_of(600), "ろっぴゃく")
        self.assertEqual(reading_of(800), "はっぴゃく")

    def test_sound_changes_combined(self):
        # 3333 は「さんぜんさんびゃくさんじゅうさん」
        self.assertEqual(reading_of(3333), "さんぜんさんびゃくさんじゅうさん")
        # 8888 は「はっせんはっぴゃくはちじゅうはち」
        self.assertEqual(reading_of(8888), "はっせんはっぴゃくはちじゅうはち")


class TestUnitsAndLongNumbers(unittest.TestCase):
    """万・億の区切りと、長い数の読みを確かめるテスト。"""

    def test_ten_thousand_and_one(self):
        # 10001 は「いちまんいち」（万の 1 と 1 の位の 1 を読む）
        self.assertEqual(reading_of(10001), "いちまんいち")

    def test_twenty_thousand(self):
        # 20000 は「にまん」
        self.assertEqual(reading_of(20000), "にまん")

    def test_hundred_thousand(self):
        # 100000 は「じゅうまん」（万の区切りの値は 10）
        self.assertEqual(reading_of(100000), "じゅうまん")

    def test_hundred_million_and_ten_thousand(self):
        # 100010000 は「いちおくいちまん」（億の 1 と万の 1 の両方を読む）
        self.assertEqual(reading_of(100010000), "いちおくいちまん")

    def test_twelve_million_345_thousand_678(self):
        # 12345678 は「せんにひゃくさんじゅうよんまんごせんろっぴゃくななじゅうはち」
        self.assertEqual(
            reading_of(12345678),
            "せんにひゃくさんじゅうよんまんごせんろっぴゃくななじゅうはち",
        )


class TestErrors(unittest.TestCase):
    """範囲外の値・型の誤りを確かめるテスト。"""

    def test_upper_bound_is_value_error(self):
        # 10^12 は上限（未満だけ受け付けるため）ValueError
        with self.assertRaises(ValueError):
            reading_of(10**12)

    def test_negative_is_value_error(self):
        # 負数は ValueError
        with self.assertRaises(ValueError):
            reading_of(-1)

    def test_bool_is_type_error(self):
        # bool は int の一種だが、TypeError
        with self.assertRaises(TypeError):
            reading_of(True)
        with self.assertRaises(TypeError):
            reading_of(False)

    def test_float_is_type_error(self):
        # float は TypeError（10.0 のように整数値でも受け付けない）
        with self.assertRaises(TypeError):
            reading_of(1.0)
        with self.assertRaises(TypeError):
            reading_of(10.5)

    def test_string_is_type_error(self):
        # 文字列は TypeError
        with self.assertRaises(TypeError):
            reading_of("1")


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名（読み）が英語名と同じ関数であることを確かめるテスト。"""

    def test_alias_is_same_function(self):
        # 日本語.読み は reading_of と同じ関数オブジェクト
        self.assertIs(日本語.読み, reading_of)

    def test_alias_returns_same_reading(self):
        # 別名で呼んでも同じ読みになる
        self.assertEqual(日本語.読み(10000), "いちまん")


if __name__ == "__main__":
    unittest.main()
