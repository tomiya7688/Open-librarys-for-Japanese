"""jp_collocation の単体テストです。

既知の値（手計算で求めた分割表）と、不正な引数の例外を確かめます。
"""

import math
import unittest

from jp_collocation import chi_square, collocations, log_likelihood, pmi

# 既知の値の検査に使う文字列です。
# 2-gram は ab, bx, xa, ab, bc, cx の 6 個、L = 7 です。
# (a, b) の 2-gram は 2 個、a で始まる 2-gram は 2 個、b で終わる 2-gram は 2 個です。
KNOWN = "abxabcx"


class PmiTest(unittest.TestCase):
    # 同じ 2 文字が常に続く並びの PMI が大きいことを確かめる。

    def test_known_value(self):
        # P(ab) = 2/6、P(a) = 2/7、P(b) = 2/7 から log2(49/12) になる
        self.assertAlmostEqual(pmi(KNOWN, "a", "b"), math.log2(49 / 12))

    def test_always_adjacent_pair(self):
        # 「猫犬」が 5 回続くので、P(猫犬) = 5/9、P(猫) = P(犬) = 1/2 から log2(20/9)
        value = pmi("猫犬" * 5, "猫", "犬")
        self.assertAlmostEqual(value, math.log2(20 / 9))
        self.assertGreater(value, 0)

    def test_absent_pair_is_negative_infinity(self):
        # 並びが無い場合は対数が定義できないので -inf
        self.assertEqual(pmi(KNOWN, "a", "z"), float("-inf"))

    def test_returns_float(self):
        self.assertIsInstance(pmi(KNOWN, "a", "b"), float)


class ChiSquareTest(unittest.TestCase):
    # 2 × 2 分割表の既知の値と一致することを確かめる。

    def test_known_table(self):
        # 分割表は o11 = 2、o12 = 0、o21 = 0、o22 = 4、n = 6
        # χ² = 6 × (2 × 4 - 0)^2 / (2 × 2 × 4 × 4) = 6
        self.assertAlmostEqual(chi_square(KNOWN, "a", "b"), 6.0)

    def test_degenerate_table_returns_zero(self):
        # "ab" は 2-gram が 1 個だけで、a で始まる並びがそれ以外に無いため
        # n - row1 = 0 となり、分母が 0 になって 0.0
        self.assertEqual(chi_square("ab", "a", "b"), 0.0)

    def test_returns_float(self):
        self.assertIsInstance(chi_square(KNOWN, "a", "b"), float)


class LogLikelihoodTest(unittest.TestCase):
    # 対数尤度比 G² の既知の値を確かめる。

    def test_known_table(self):
        # 観測 (o11, o12, o21, o22) = (2, 0, 0, 4)、期待値 (E11, E22) = (2/3, 8/3) で
        # 寄与は 2 × (2 ln 3 + 4 ln 1.5) = 4 ln 3 + 8 ln 1.5
        expected = 4 * math.log(3) + 8 * math.log(1.5)
        self.assertAlmostEqual(log_likelihood(KNOWN, "a", "b"), expected)

    def test_absent_pair_is_zero(self):
        # 観測値が期待値と一致する（寄与が無い）ので 0
        self.assertAlmostEqual(log_likelihood(KNOWN, "a", "z"), 0.0)


class CollocationsTest(unittest.TestCase):
    # 連語の一覧の並び順と件数を確かめる。

    def test_min_count_filters_candidates(self):
        # 出現 2 回以上の "ab" だけが残る
        result = collocations(KNOWN)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0], "ab")
        self.assertAlmostEqual(result[0][1], math.log2(49 / 12))

    def test_tie_is_sorted_lexically(self):
        # "aba" の ab と ba は同じ PMI（log2(9/4)）なので辞書順になる
        result = collocations("aba", min_count=1)
        self.assertEqual([name for name, _ in result], ["ab", "ba"])
        self.assertAlmostEqual(result[0][1], math.log2(9 / 4))
        self.assertAlmostEqual(result[1][1], math.log2(9 / 4))

    def test_scores_are_descending(self):
        for measure in ("pmi", "chi_square", "log_likelihood"):
            result = collocations(KNOWN, measure=measure, min_count=1)
            scores = [score for _, score in result]
            self.assertEqual(scores, sorted(scores, reverse=True), measure)

    def test_each_measure_returns_pairs(self):
        for measure in ("pmi", "chi_square", "log_likelihood"):
            result = collocations(KNOWN, measure=measure, min_count=1)
            self.assertTrue(all(isinstance(item, tuple) for item in result))
            self.assertTrue(all(isinstance(item[1], float) for item in result))

    def test_no_candidates_returns_empty_list(self):
        self.assertEqual(collocations("abc", min_count=2), [])


class ValidationTest(unittest.TestCase):
    # 不正な引数で正しい例外が出ることを確かめる。

    def test_text_type_error(self):
        with self.assertRaises(TypeError):
            pmi(123, "a", "b")
        with self.assertRaises(TypeError):
            chi_square(None, "a", "b")
        with self.assertRaises(TypeError):
            log_likelihood(True, "a", "b")
        with self.assertRaises(TypeError):
            collocations(["ab"])

    def test_text_too_short_value_error(self):
        with self.assertRaises(ValueError):
            pmi("a", "a", "b")
        with self.assertRaises(ValueError):
            collocations("")

    def test_char_type_error(self):
        with self.assertRaises(TypeError):
            pmi(KNOWN, 1, "b")
        with self.assertRaises(TypeError):
            chi_square(KNOWN, "a", None)

    def test_char_length_value_error(self):
        with self.assertRaises(ValueError):
            pmi(KNOWN, "ab", "b")
        with self.assertRaises(ValueError):
            log_likelihood(KNOWN, "a", "")

    def test_measure_type_error(self):
        with self.assertRaises(TypeError):
            collocations(KNOWN, measure=1)

    def test_measure_value_error(self):
        with self.assertRaises(ValueError):
            collocations(KNOWN, measure="mi")

    def test_min_count_type_error(self):
        with self.assertRaises(TypeError):
            collocations(KNOWN, min_count="2")
        with self.assertRaises(TypeError):
            collocations(KNOWN, min_count=True)

    def test_min_count_value_error(self):
        with self.assertRaises(ValueError):
            collocations(KNOWN, min_count=0)


class AliasTest(unittest.TestCase):
    # 日本語の別名が同じ関数オブジェクトを指すことを確かめる。

    def test_japanese_aliases_are_same_objects(self):
        import 日本語

        self.assertIs(日本語.相互情報量, pmi)
        self.assertIs(日本語.カイ二乗値, chi_square)
        self.assertIs(日本語.対数尤度比, log_likelihood)
        self.assertIs(日本語.連語, collocations)


if __name__ == "__main__":
    unittest.main()
