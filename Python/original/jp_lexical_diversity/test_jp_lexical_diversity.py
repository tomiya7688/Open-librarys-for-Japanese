"""jp_lexical_diversity の単体テスト（unittest）。

期待値は、設計書の規則と各式から手計算した値だけを書く。
"""

import unittest

from jp_lexical_diversity import type_token_ratio, yule_k, simpson_d
import 日本語


class TestTypeTokenRatio(unittest.TestCase):
    """語種率（type_token_ratio）を確かめるテスト。"""

    def test_all_distinct_is_one(self):
        # 「あいうえお」は 5 文字すべて異なるので 1.0
        self.assertEqual(type_token_ratio("あいうえお"), 1.0)

    def test_repeated_same_character_is_one_third(self):
        # 「あああ」は異なる文字 1 つ / 全 3 文字 = 1/3
        self.assertAlmostEqual(type_token_ratio("あああ"), 1 / 3)

    def test_whitespace_is_not_counted(self):
        # 空白を除くと「あああ」になるので 1/3 と同じ
        self.assertAlmostEqual(type_token_ratio("あ あ　あ\n"), 1 / 3)

    def test_empty_and_whitespace_only_is_zero(self):
        # 空文字・空白だけは ValueError にせず 0.0
        self.assertEqual(type_token_ratio(""), 0.0)
        self.assertEqual(type_token_ratio(" \t\n　"), 0.0)


class TestYuleK(unittest.TestCase):
    """ユール K（yule_k）を確かめるテスト。"""

    def test_repeated_character_is_larger_than_diverse(self):
        # 同じ文字の繰り返しは、多様な文字列より K が大きい
        self.assertGreater(yule_k("あああああ"), yule_k("あいうえお"))

    def test_all_distinct_is_zero(self):
        # 全文字が異なるなら Σf^2 = N なので K = 0
        self.assertEqual(yule_k("あいうえお"), 0.0)

    def test_hand_calculated_value(self):
        # 「あああ」は N=3, f=3。K = 10^4 × (9 - 3) / 9 = 20000/3
        self.assertAlmostEqual(yule_k("あああ"), 10000.0 * 6 / 9)

    def test_empty_and_whitespace_only_is_zero(self):
        # 空白だけは 0.0 を返す
        self.assertEqual(yule_k(""), 0.0)
        self.assertEqual(yule_k("　 "), 0.0)


class TestSimpsonD(unittest.TestCase):
    """シンプソン D（simpson_d）を確かめるテスト。"""

    def test_hand_calculated_value_for_aiai(self):
        # 「あいあい」は N=4, あ=2, い=2。Σn(n-1) = 2 + 2 = 4, N(N-1) = 12
        # D = 1 - 4/12 = 2/3
        self.assertAlmostEqual(simpson_d("あいあい"), 2 / 3)

    def test_all_distinct_is_one(self):
        # 全文字が異なるなら Σn(n-1) = 0 なので D = 1.0
        self.assertEqual(simpson_d("あいうえお"), 1.0)

    def test_single_character_is_zero(self):
        # 1 文字は分母 N(N-1) が 0 になるので 0.0
        self.assertEqual(simpson_d("あ"), 0.0)

    def test_empty_and_whitespace_only_is_zero(self):
        # 空白だけは 0.0 を返す
        self.assertEqual(simpson_d(""), 0.0)
        self.assertEqual(simpson_d(" \n"), 0.0)


class TestTypeErrors(unittest.TestCase):
    """str 以外の入力が TypeError になることを確かめるテスト。"""

    def test_non_str_raises_type_error(self):
        # str 以外は 3 つの関数とも TypeError
        for func in (type_token_ratio, yule_k, simpson_d):
            with self.subTest(func=func.__name__):
                with self.assertRaises(TypeError):
                    func(None)
                with self.assertRaises(TypeError):
                    func(123)

    def test_bytes_raises_type_error(self):
        # bytes も str ではないので TypeError
        for func in (type_token_ratio, yule_k, simpson_d):
            with self.subTest(func=func.__name__):
                with self.assertRaises(TypeError):
                    func("あいあい".encode("utf-8"))


class TestJapaneseAliases(unittest.TestCase):
    """日本語別名が英語名と同じ関数オブジェクトであることを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は本体と同じ関数
        self.assertIs(日本語.語種率, type_token_ratio)
        self.assertIs(日本語.ユール_K, yule_k)
        self.assertIs(日本語.シンプソン_D, simpson_d)


if __name__ == "__main__":
    unittest.main()
