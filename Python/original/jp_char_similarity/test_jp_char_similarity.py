"""jp_char_similarity の単体テスト。

設計書 docs/libraries/jp-char-similarity.md のテスト方針に沿って確かめます。
"""

import unittest

from jp_char_similarity import bigrams, dice_similarity
import 日本語


class BigramsTest(unittest.TestCase):
    """bigrams の 2-gram 切り出しを確かめるテスト。"""

    def test_隣接する2文字の集合になる(self):
        # 「日本語」は「日本」「本語」の 2 つ
        self.assertEqual(bigrams("日本語"), frozenset({"日本", "本語"}))

    def test_重複した2gramは1つにまとまる(self):
        # 「ああああ」の 2-gram は「ああ」だけ
        self.assertEqual(bigrams("ああああ"), frozenset({"ああ"}))

    def test_1文字以下は空の集合になる(self):
        self.assertEqual(bigrams(""), frozenset())
        self.assertEqual(bigrams("日"), frozenset())

    def test_戻り値はfrozensetである(self):
        self.assertIsInstance(bigrams("日本語"), frozenset)

    def test_大文字小文字と全角半角は区別する(self):
        self.assertNotEqual(bigrams("Ab"), bigrams("ab"))
        self.assertEqual(bigrams("ＡＢ"), frozenset({"ＡＢ"}))
        self.assertEqual(bigrams("AB"), frozenset({"AB"}))
        self.assertNotEqual(bigrams("ＡＢ"), bigrams("AB"))

    def test_str以外はTypeErrorになる(self):
        for value in (None, 123, b"abc", ["a", "b"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    bigrams(value)


class DiceSimilarityTest(unittest.TestCase):
    """dice_similarity の類似度計算を確かめるテスト。"""

    def test_同じ文字列は1_0になる(self):
        self.assertEqual(dice_similarity("日本語", "日本語"), 1.0)
        self.assertEqual(dice_similarity("ab", "ab"), 1.0)

    def test_共通の2gramが無い文字列は0_0になる(self):
        self.assertEqual(dice_similarity("日本語", "英語"), 0.0)
        self.assertEqual(dice_similarity("ab", "cd"), 0.0)

    def test_手計算の値と一致する(self):
        # X = {日本, 本語}、Y = {日本, 本語, 語学}。共通は 2 個
        # Dice = 2 * 2 / (2 + 3) = 0.8
        self.assertAlmostEqual(dice_similarity("日本語", "日本語学"), 0.8)

    def test_空文字同士は1_0になる(self):
        self.assertEqual(dice_similarity("", ""), 1.0)
        self.assertEqual(dice_similarity("日", "字"), 1.0)

    def test_片方だけ空なら0_0になる(self):
        self.assertEqual(dice_similarity("", "日本語"), 0.0)
        self.assertEqual(dice_similarity("日本語", ""), 0.0)

    def test_戻り値はfloatである(self):
        self.assertIsInstance(dice_similarity("日本語", "日本語学"), float)
        self.assertIsInstance(dice_similarity("", ""), float)

    def test_対称性がある(self):
        pairs = [("日本語", "日本語学"), ("ab", "bc"), ("", "日本語"), ("あいう", "いうえ")]
        for a, b in pairs:
            with self.subTest(a=a, b=b):
                self.assertEqual(dice_similarity(a, b), dice_similarity(b, a))

    def test_strならTypeErrorになる(self):
        # 第 1 引数が不正
        with self.assertRaises(TypeError):
            dice_similarity(None, "日本語")
        # 第 2 引数が不正
        with self.assertRaises(TypeError):
            dice_similarity("日本語", 1)
        with self.assertRaises(TypeError):
            dice_similarity(b"ab", "ab")


class JapaneseAliasTest(unittest.TestCase):
    """日本語別名モジュールが同じ関数を指すことを確かめるテスト。"""

    def test_文字二字列は_bigramsと同じ関数である(self):
        self.assertIs(日本語.文字二字列, bigrams)

    def test_類似度は_dice_similarityと同じ関数である(self):
        self.assertIs(日本語.類似度, dice_similarity)

    def test_別名経由でも同じ結果になる(self):
        self.assertEqual(日本語.類似度("日本語", "日本語学"), dice_similarity("日本語", "日本語学"))


if __name__ == "__main__":
    unittest.main()
