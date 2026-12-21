"""jp_text_entropy の単体テスト（unittest）。

期待値は、設計書の規則と Shannon の式から手計算した値だけを書く。
"""

import unittest

from jp_text_entropy import shannon_entropy, normalized_entropy
import 日本語


class TestShannonEntropy(unittest.TestCase):
    """文字エントロピー（shannon_entropy）を確かめるテスト。"""

    def test_empty_string_is_zero(self):
        # 空文字は ValueError にせず 0.0 を返す
        self.assertEqual(shannon_entropy(""), 0.0)

    def test_repeated_same_character_is_zero(self):
        # 同じ文字の繰り返し（「あああ」）は種類が 1 つなので 0.0
        self.assertEqual(shannon_entropy("あああ"), 0.0)
        self.assertEqual(shannon_entropy("aaaaaaaa"), 0.0)

    def test_two_kinds_equal_ratio_is_one_bit(self):
        # 「あいあい」は 2 種類が 1:1 なので p=0.5 が 2 つ、H = 1.0 bit
        self.assertEqual(shannon_entropy("あいあい"), 1.0)

    def test_four_kinds_equal_probability_is_two_bits(self):
        # 「あいうえ」の 4 種類が等確率なら H = 2.0 bit
        self.assertEqual(shannon_entropy("あいうえ"), 2.0)
        self.assertEqual(shannon_entropy("あいうえあいうえ"), 2.0)

    def test_returns_float(self):
        # 戻り値は float
        self.assertIsInstance(shannon_entropy("あいうえ"), float)
        self.assertIsInstance(shannon_entropy(""), float)
        self.assertIsInstance(shannon_entropy("あああ"), float)

    def test_spaces_are_counted(self):
        # 空白も文字として数える。「あ い」は あ・空白・い の 3 種類で等確率ではない
        # 「ab」は 2 種類 1:1 で 1.0。「a b」は 3 文字で a・空白・b が等確率
        self.assertEqual(shannon_entropy("ab"), 1.0)
        self.assertAlmostEqual(shannon_entropy("a b"), 1.584962500721156, places=12)

    def test_code_point_unit(self):
        # 補助面の 1 文字（U+20000）は 1 コードポイントとして数える
        # 「\U00020000\U00020001」は 2 種類 1:1 で 1.0
        self.assertEqual(shannon_entropy("\U00020000\U00020001"), 1.0)
        # 同じ補助面の文字の繰り返しは 0.0
        self.assertEqual(shannon_entropy("\U00020000\U00020000"), 0.0)

    def test_non_str_raises_type_error(self):
        # str 以外（bytes・None・int・list）は TypeError
        for bad in (b"abc", None, 123, ["あ", "い"]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    shannon_entropy(bad)


class TestNormalizedEntropy(unittest.TestCase):
    """正規化エントロピー（normalized_entropy）を確かめるテスト。"""

    def test_empty_string_is_zero(self):
        # 空文字は 0.0
        self.assertEqual(normalized_entropy(""), 0.0)

    def test_single_kind_is_zero(self):
        # 種類が 1 つだけ（「あああ」）は log2(1) で割らず 0.0
        self.assertEqual(normalized_entropy("あああ"), 0.0)

    def test_equal_distribution_is_one(self):
        # 4 種類が等確率なら H = 2.0、log2(4) = 2.0 で割って 1.0
        self.assertEqual(normalized_entropy("あいうえ"), 1.0)
        # 2 種類が 1:1 でも 1.0
        self.assertEqual(normalized_entropy("あいあい"), 1.0)

    def test_skewed_distribution_is_between_zero_and_one(self):
        # 「あああい」は p=0.75, 0.25。H ≈ 0.8113 bit、log2(2)=1 で割っても同じ
        value = normalized_entropy("あああい")
        self.assertAlmostEqual(value, 0.8112781244591328, places=12)
        self.assertGreater(value, 0.0)
        self.assertLess(value, 1.0)

    def test_range_is_within_zero_and_one(self):
        # いろいろな文字列でも 0.0 以上 1.0 以下に収まる
        samples = [
            "",
            "あ",
            "あああ",
            "あいあい",
            "あいうえお かきくけこ",
            "abcdefghijklmnop",
            "aaaaaaaaaaaaaaaaaaab",
            "日本語のテキスト 日本語 ABC abc 123 ！？",
            "\U00020000\U00020001\U00020002",
        ]
        for text in samples:
            with self.subTest(text=text):
                value = normalized_entropy(text)
                self.assertIsInstance(value, float)
                self.assertGreaterEqual(value, 0.0)
                self.assertLessEqual(value, 1.0)

    def test_non_str_raises_type_error(self):
        # str 以外（bytes・None・int・list）は TypeError
        for bad in (b"abc", None, 123, ["あ", "い"]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    normalized_entropy(bad)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）を確かめるテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 日本語名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.文字エントロピー, shannon_entropy)
        self.assertIs(日本語.正規化エントロピー, normalized_entropy)

    def test_alias_values(self):
        # 別名で呼んでも同じ結果
        self.assertEqual(日本語.文字エントロピー("あいうえ"), 2.0)
        self.assertEqual(日本語.正規化エントロピー("あいうえ"), 1.0)


if __name__ == "__main__":
    unittest.main()
