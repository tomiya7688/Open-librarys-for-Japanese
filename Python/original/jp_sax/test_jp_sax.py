"""jp_sax の単体テスト（unittest）。

期待値は、設計書の規則（既知の系列の記号列・同一系列の距離 0・範囲外の ValueError）と、
正規分布の分位点の定義から求めた値だけを書く。
"""

import math
import statistics
import unittest

from jp_sax import sax_mindist, sax_transform
import 日本語


class TestKnownWords(unittest.TestCase):
    """既知の系列で記号列が一致するかのテスト。"""

    def test_two_level_series(self):
        # 平均 0・標準偏差 1 の [-1, -1, 1, 1]。PAA で [-1, 1]。alphabet 4 の境界 ±0.6745 の外側なので a と d
        self.assertEqual(sax_transform([-1, -1, 1, 1], 2, 4), "ad")

    def test_ramp_series_alphabet_four(self):
        # 1〜8 を正規化し、2 つずつの区分平均は -1.31, -0.44, 0.44, 1.31 で、順に a, b, c, d
        self.assertEqual(sax_transform([1, 2, 3, 4, 5, 6, 7, 8], 4, 4), "abcd")

    def test_word_length_equals_segments(self):
        # 記号列の長さは区分数と同じ
        word = sax_transform(list(range(20)), 5, 3)
        self.assertEqual(len(word), 5)

    def test_symbols_are_within_alphabet(self):
        # 記号は a から alphabet_size 番目まで
        word = sax_transform([3.0, -2.0, 0.5, 8.0, -7.0, 1.0], 3, 5)
        self.assertTrue(set(word) <= set("abcde"))

    def test_uneven_segment_length(self):
        # 長さ 7 を区分数 3 で割ると割り切れないが、例外にならず長さ 3 の記号列になる
        word = sax_transform([1, 2, 3, 4, 5, 6, 7], 3, 3)
        self.assertEqual(len(word), 3)
        # 区分は [0,2), [2,4), [4,7) で、平均の順は増加するので記号も a, b, c の順
        self.assertEqual(word, "abc")


class TestConstantSeries(unittest.TestCase):
    """標準偏差が 0 の系列のテスト。"""

    def test_constant_gives_middle_symbol(self):
        # 全部同じ値なら、中央の記号（alphabet_size // 2 の添字）を区分数だけ並べる
        self.assertEqual(sax_transform([3, 3, 3, 3], 2, 4), "cc")

    def test_constant_odd_alphabet(self):
        # alphabet 3 の中央は b
        self.assertEqual(sax_transform([0.1, 0.1, 0.1], 3, 3), "bbb")

    def test_repeated_float_value_is_constant(self):
        # 浮動小数点の値が同じ並びでも、平均の計算誤差で標準偏差が 0 にならない場合を避け、定数として扱う
        self.assertEqual(sax_transform([0.1, 0.1, 0.1], 3, 4), "ccc")


class TestMindist(unittest.TestCase):
    """距離の下限のテスト。"""

    def test_same_word_distance_is_zero(self):
        # 同一の記号列の距離は 0
        self.assertEqual(sax_mindist("abcd", "abcd", 4, 8), 0.0)

    def test_adjacent_symbols_distance_is_zero(self):
        # 差が 1 以下の記号だけからなる組の距離は 0
        self.assertAlmostEqual(sax_mindist("ab", "bc", 4, 8), 0.0)

    def test_far_symbols_hand_computed(self):
        # alphabet 4 で "ad" と "da"。各位置の項は cell(a,d) = beta[2] - beta[0] = 2 * z(0.75)
        # 距離 = sqrt(n / w) * sqrt(sum cell^2) = sqrt(8 / 2) * sqrt(2 * (2z)^2) = 4 * sqrt(2) * z
        z = statistics.NormalDist().inv_cdf(0.75)
        expected = 4 * math.sqrt(2) * z
        self.assertAlmostEqual(sax_mindist("ad", "da", 4, 8), expected)

    def test_distance_is_symmetric(self):
        # 距離は引数の順序に依らない
        self.assertAlmostEqual(sax_mindist("aa", "dd", 4, 8), sax_mindist("dd", "aa", 4, 8))

    def test_distance_is_non_negative(self):
        self.assertGreaterEqual(sax_mindist("ace", "eca", 5, 9), 0.0)


class TestInvalidInput(unittest.TestCase):
    """不正な引数の例外のテスト。"""

    def test_alphabet_below_two_raises(self):
        with self.assertRaises(ValueError):
            sax_transform([1, 2, 3], 2, 1)

    def test_alphabet_above_ten_raises(self):
        with self.assertRaises(ValueError):
            sax_transform([1, 2, 3], 2, 11)

    def test_alphabet_boundaries_are_accepted(self):
        # 2 と 10 は許される
        self.assertEqual(len(sax_transform([1, 2, 3, 4], 2, 2)), 2)
        self.assertEqual(len(sax_transform([1, 2, 3, 4], 2, 10)), 2)

    def test_alphabet_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            sax_transform([1, 2, 3], 2, True)

    def test_segments_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            sax_transform([1, 2, 3], 0, 4)
        with self.assertRaises(ValueError):
            sax_transform([1, 2, 3], 4, 4)

    def test_empty_series_raises(self):
        with self.assertRaises(ValueError):
            sax_transform([], 1, 4)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            sax_transform([1.0, float("nan")], 1, 4)

    def test_non_number_raises_type_error(self):
        with self.assertRaises(TypeError):
            sax_transform([1, "2"], 1, 4)

    def test_mindist_different_lengths_raises(self):
        with self.assertRaises(ValueError):
            sax_mindist("ab", "abc", 4, 8)

    def test_mindist_symbol_out_of_alphabet_raises(self):
        # alphabet 3 では 'd' は使えない
        with self.assertRaises(ValueError):
            sax_mindist("ad", "aa", 3, 8)

    def test_mindist_series_length_shorter_than_word_raises(self):
        with self.assertRaises(ValueError):
            sax_mindist("abcd", "abcd", 4, 3)

    def test_mindist_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            sax_mindist(["a"], ["a"], 4, 1)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名が同じ関数を指すことのテスト。"""

    def test_transform_alias_is_same_function(self):
        self.assertIs(日本語.記号化時系列, sax_transform)

    def test_mindist_alias_is_same_function(self):
        self.assertIs(日本語.記号化時系列_距離下限, sax_mindist)

    def test_alias_gives_same_result(self):
        self.assertEqual(日本語.記号化時系列([-1, -1, 1, 1], 2, 4), "ad")


if __name__ == "__main__":
    unittest.main()
