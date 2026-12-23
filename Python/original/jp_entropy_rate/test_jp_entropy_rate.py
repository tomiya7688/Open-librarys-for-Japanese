"""jp_entropy_rate の単体テスト（unittest）。

期待値は、設計書の規則（条件付きエントロピーの差分・空文字・例外）から手計算した値だけを書く。
"""

import math
import unittest

from jp_entropy_rate import conditional_entropy, entropy_rate
import 日本語


class TestLowEntropy(unittest.TestCase):
    """同じ文字が続く文字列のエントロピー率のテスト。"""

    def test_repeated_character_is_near_zero(self):
        # 同じ文字の列は予測が完全に当たるため、エントロピー率は 0 に近い
        self.assertLess(entropy_rate("あ" * 20, order=2), 1e-9)

    def test_repeated_character_order_one_is_zero(self):
        # 1 種類の文字だけなら、文字の出現分布のエントロピーは 0
        self.assertAlmostEqual(conditional_entropy("aaaaaaaaaa", 1), 0.0)


class TestHighEntropy(unittest.TestCase):
    """全部違う文字の列のエントロピーのテスト。"""

    def test_all_distinct_characters_order_one(self):
        # 8 種類が 1 回ずつなら、一様分布なので log2(8) = 3 ビット
        self.assertAlmostEqual(entropy_rate("abcdefgh", order=1), 3.0)

    def test_all_distinct_japanese_characters_order_one(self):
        # 日本語の文字でも、8 種類が 1 回ずつなら 3 ビット
        self.assertAlmostEqual(entropy_rate("一二三四五六七八", order=1), 3.0)

    def test_distinct_is_larger_than_repeated(self):
        # 全部違う文字の列の方が、同じ文字の列より大きい
        self.assertGreater(entropy_rate("abcdefgh", order=1), entropy_rate("aaaaaaaa", order=1))


class TestExactValues(unittest.TestCase):
    """手計算した値との一致のテスト。"""

    def test_order_one_two_symbols(self):
        # "aab" は a が 2/3、b が 1/3 なので -(2/3)log2(2/3) - (1/3)log2(1/3)
        expected = -(2 / 3) * math.log2(2 / 3) - (1 / 3) * math.log2(1 / 3)
        self.assertAlmostEqual(entropy_rate("aab", order=1), expected)

    def test_order_two_difference_of_block_entropies(self):
        # "aabb" の 2-gram は aa, ab, bb の 3 種類が 1 回ずつ（H2 = log2 3）。
        # 1-gram は a が 2 回、b が 2 回（H1 = 1）。差分は log2 3 - 1
        self.assertAlmostEqual(conditional_entropy("aabb", 2), math.log2(3) - 1)

    def test_entropy_rate_default_order_is_two(self):
        # 既定の order は 2 で、conditional_entropy(text, 2) と同じ値になる
        self.assertAlmostEqual(entropy_rate("aabb"), conditional_entropy("aabb", 2))


class TestEmptyText(unittest.TestCase):
    """空文字の扱いのテスト。"""

    def test_empty_text_returns_zero(self):
        # 空文字は 0.0 になる（長さの検査より先に判定する）
        self.assertEqual(entropy_rate(""), 0.0)
        self.assertEqual(conditional_entropy("", 3), 0.0)


class TestErrors(unittest.TestCase):
    """不正な引数の例外のテスト。"""

    def test_text_shorter_than_order_raises_value_error(self):
        # 1 文字しか無いのに order 2 は、規則により ValueError
        with self.assertRaises(ValueError):
            entropy_rate("a", order=2)

    def test_order_zero_raises_value_error(self):
        # order が 1 未満は ValueError
        with self.assertRaises(ValueError):
            conditional_entropy("abc", 0)

    def test_negative_order_raises_value_error(self):
        # 負の order も ValueError
        with self.assertRaises(ValueError):
            entropy_rate("abc", order=-1)

    def test_bool_order_raises_type_error(self):
        # bool は int の部分類だが、TypeError として拒否する
        with self.assertRaises(TypeError):
            entropy_rate("abc", order=True)

    def test_float_order_raises_type_error(self):
        # float の次数は TypeError
        with self.assertRaises(TypeError):
            conditional_entropy("abc", 2.0)

    def test_non_str_text_raises_type_error(self):
        # str 以外の text は TypeError
        with self.assertRaises(TypeError):
            entropy_rate(None)
        with self.assertRaises(TypeError):
            conditional_entropy(b"abc", 1)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名のテスト。"""

    def test_alias_is_same_function(self):
        # 別名は同じ関数オブジェクトを指す
        self.assertIs(日本語.エントロピー率, entropy_rate)
        self.assertIs(日本語.条件付きエントロピー, conditional_entropy)

    def test_alias_returns_same_value(self):
        # 別名で呼んでも同じ値になる
        self.assertAlmostEqual(日本語.エントロピー率("東京東京", order=1), 1.0)


if __name__ == "__main__":
    unittest.main()
