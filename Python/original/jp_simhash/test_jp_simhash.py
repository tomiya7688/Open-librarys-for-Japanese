"""jp_simhash の単体テスト（unittest）。

期待値は、設計書の規則（空文字は 0、n-gram の重み、閾値、範囲外の ValueError）と、性質（同一性・語順の近さ）から決めた値だけを書く。
"""

import unittest

from jp_simhash import hamming_distance, is_near_duplicate, simhash
import 日本語


class TestFingerprintBasics(unittest.TestCase):
    """空文字・1 文字・同一文字列の指紋のテスト。"""

    def test_empty_text_fingerprint_is_zero(self):
        # 空文字の指紋は 0 とする
        self.assertEqual(simhash(""), 0)

    def test_single_character_fingerprint_is_stable(self):
        # 1 文字の文章は全体を 1 つの n-gram として扱うため、0 以外になり、同じ値が再現する
        fp = simhash("あ")
        self.assertEqual(fp, simhash("あ"))
        self.assertNotEqual(fp, 0)
        self.assertTrue(0 <= fp < 2 ** 64)

    def test_identical_text_has_same_fingerprint(self):
        # 同一文字列の指紋は一致する
        text = "東京都庁の展望台から見た夜景"
        self.assertEqual(simhash(text), simhash(text))

    def test_fingerprint_fits_in_bits(self):
        # bits が 8 のとき、指紋は 0 以上 256 未満に収まる
        fp = simhash("東京都庁の展望台", bits=8)
        self.assertTrue(0 <= fp < 2 ** 8)


class TestWordOrderSimilarity(unittest.TestCase):
    """語順だけ違う文と無関係な文の距離のテスト。"""

    def test_reordered_sentence_is_closer_than_unrelated(self):
        # 語順だけ違う文の距離は、無関係な文との距離より小さい
        original = simhash("今日は晴れです")
        reordered = simhash("晴れです今日は")
        unrelated_1 = simhash("量子計算機の理論的限界について")
        unrelated_2 = simhash("東京都庁の展望台から見た夜景")
        near = hamming_distance(original, reordered)
        self.assertLess(near, hamming_distance(original, unrelated_1))
        self.assertLess(near, hamming_distance(original, unrelated_2))

    def test_reordered_sentence_is_near_duplicate(self):
        # 語順だけ違う文は、既定の閾値 3 以下には入らないが、無関係な文よりは近い
        original = simhash("今日は晴れです")
        reordered = simhash("晴れです今日は")
        self.assertFalse(is_near_duplicate(original, reordered))
        self.assertTrue(is_near_duplicate(original, reordered, threshold=7))


class TestHammingDistance(unittest.TestCase):
    """hamming_distance の値のテスト。"""

    def test_same_value_has_zero_distance(self):
        # 同じ値の距離は 0
        self.assertEqual(hamming_distance(5, 5), 0)

    def test_counts_differing_bits(self):
        # 0b1011 と 0b0001 は 2 ビット違う
        self.assertEqual(hamming_distance(0b1011, 0b0001), 2)

    def test_max_64_bit_values(self):
        # 全ビットが違うとき距離は 64
        self.assertEqual(hamming_distance(0, 2 ** 64 - 1), 64)


class TestNearDuplicate(unittest.TestCase):
    """is_near_duplicate の閾値のテスト。"""

    def test_threshold_boundary_is_inclusive(self):
        # 距離 3 は既定の閾値 3 以下なので True、距離 4 は False
        self.assertTrue(is_near_duplicate(0b0111, 0))
        self.assertFalse(is_near_duplicate(0b01111, 0))

    def test_custom_threshold(self):
        # 閾値を 0 にすると、違うビットが 1 つでもあれば False
        self.assertTrue(is_near_duplicate(7, 7, threshold=0))
        self.assertFalse(is_near_duplicate(7, 6, threshold=0))


class TestArgumentErrors(unittest.TestCase):
    """範囲外・型違いの引数のテスト。"""

    def test_n_below_one_raises_value_error(self):
        # n が 1 未満は ValueError
        with self.assertRaises(ValueError):
            simhash("東京", n=0)

    def test_bits_out_of_range_raises_value_error(self):
        # bits が 1 未満、または 64 を超えると ValueError
        with self.assertRaises(ValueError):
            simhash("東京", bits=0)
        with self.assertRaises(ValueError):
            simhash("東京", bits=65)

    def test_negative_threshold_raises_value_error(self):
        # 閾値が負は ValueError
        with self.assertRaises(ValueError):
            is_near_duplicate(1, 2, threshold=-1)

    def test_out_of_range_fingerprint_raises_value_error(self):
        # 指紋が 0 未満、または 2^64 以上は ValueError
        with self.assertRaises(ValueError):
            hamming_distance(-1, 0)
        with self.assertRaises(ValueError):
            hamming_distance(0, 2 ** 64)

    def test_non_str_text_raises_type_error(self):
        # text が str でなければ TypeError
        with self.assertRaises(TypeError):
            simhash(None)

    def test_bool_argument_raises_type_error(self):
        # bool は int として扱わず TypeError
        with self.assertRaises(TypeError):
            simhash("東京", n=True)
        with self.assertRaises(TypeError):
            hamming_distance(True, 0)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が同じ関数を指すことのテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.指紋, simhash)
        self.assertIs(日本語.ハミング距離, hamming_distance)
        self.assertIs(日本語.近い重複か, is_near_duplicate)


if __name__ == "__main__":
    unittest.main()
