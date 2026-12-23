"""jp_minhash の単体テスト（unittest）。

期待値は、設計書の規則（2-gram・空の署名の最大値・一致割合）から手計算した値だけを書く。
"""

import unittest

from jp_minhash import bigram_set, estimate_jaccard, minhash_signature
import 日本語

# 8 バイトのハッシュ値の最大値（2 の 64 乗 - 1）
MAX_HASH = 2**64 - 1


class TestBigramSet(unittest.TestCase):
    """文字 2-gram の集合のテスト。"""

    def test_bigrams_of_short_text(self):
        # 「東京都」の 2-gram は「東京」「京都」
        self.assertEqual(bigram_set("東京都"), frozenset({"東京", "京都"}))

    def test_spaces_are_kept(self):
        # 空白は除かず、2-gram の一部として残す
        self.assertEqual(bigram_set("東 京"), frozenset({"東 ", " 京"}))

    def test_duplicates_are_removed(self):
        # 同じ 2-gram が複数あっても集合では 1 つになる
        # 「東京東京」の 2-gram は 東京・京東・東京 の 3 個だが、集合にすると 2 個
        self.assertEqual(bigram_set("東京東京"), frozenset({"東京", "京東"}))

    def test_text_with_one_char_has_no_bigram(self):
        # 1 文字以下なら空の集合
        self.assertEqual(bigram_set("東"), frozenset())
        self.assertEqual(bigram_set(""), frozenset())


class TestSignature(unittest.TestCase):
    """署名の作り方のテスト。"""

    def test_signature_length_is_num_perm(self):
        # 署名の長さは num_perm と同じ
        self.assertEqual(len(minhash_signature("東京都庁", num_perm=16)), 16)

    def test_empty_bigram_set_gives_max_values(self):
        # 2-gram が 0 個のときは全要素を最大値にする
        self.assertEqual(minhash_signature("東", num_perm=4), [MAX_HASH] * 4)

    def test_same_seed_gives_same_signature(self):
        # 同じ文字列・同じ seed なら同じ署名になる
        self.assertEqual(
            minhash_signature("東京都庁", seed=7),
            minhash_signature("東京都庁", seed=7),
        )

    def test_different_seed_gives_different_signature(self):
        # seed が違えば署名も違う
        self.assertNotEqual(
            minhash_signature("東京都庁", seed=1),
            minhash_signature("東京都庁", seed=2),
        )

    def test_values_are_64_bit_ints(self):
        # 各要素は 0 以上 2 の 64 乗未満の int
        for value in minhash_signature("東京都庁", num_perm=8):
            self.assertIsInstance(value, int)
            self.assertTrue(0 <= value <= MAX_HASH)


class TestEstimate(unittest.TestCase):
    """Jaccard 類似度の推定のテスト。"""

    def test_same_text_estimates_one(self):
        # 同一文字列の推定値は 1.0
        sig = minhash_signature("東京都庁舎")
        self.assertEqual(estimate_jaccard(sig, sig), 1.0)

    def test_disjoint_text_estimates_small(self):
        # 2-gram が全く重ならない文字列の推定値は小さい
        a = minhash_signature("東京都庁舎", num_perm=256)
        b = minhash_signature("ああいうえおか", num_perm=256)
        self.assertLess(estimate_jaccard(a, b), 0.1)

    def test_hand_computed_match_ratio(self):
        # 4 要素中 2 要素が一致するので 0.5
        self.assertEqual(estimate_jaccard([1, 2, 3, 4], [1, 0, 3, 0]), 0.5)

    def test_tuple_signature_is_accepted(self):
        # tuple の署名も受け付ける
        self.assertEqual(estimate_jaccard((1, 2), (1, 2)), 1.0)


class TestValueError(unittest.TestCase):
    """範囲外や不正な長さが ValueError になることのテスト。"""

    def test_different_lengths_raise_value_error(self):
        # 署名の長さが違うと ValueError
        with self.assertRaises(ValueError):
            estimate_jaccard([1, 2], [1])

    def test_empty_signature_raises_value_error(self):
        # 空の署名は ValueError
        with self.assertRaises(ValueError):
            estimate_jaccard([], [])
        with self.assertRaises(ValueError):
            estimate_jaccard([1], [])

    def test_num_perm_below_one_raises_value_error(self):
        # num_perm は 1 以上
        with self.assertRaises(ValueError):
            minhash_signature("東京", num_perm=0)

    def test_seed_out_of_range_raises_value_error(self):
        # seed は 0 以上 2 の 64 乗未満
        with self.assertRaises(ValueError):
            minhash_signature("東京", seed=-1)
        with self.assertRaises(ValueError):
            minhash_signature("東京", seed=2**64)


class TestTypeError(unittest.TestCase):
    """型違いが TypeError になることのテスト。"""

    def test_text_not_str_raises_type_error(self):
        # text は str のみ
        for bad in (None, 1, "東京".encode("utf-8")):
            with self.subTest(text=bad):
                with self.assertRaises(TypeError):
                    bigram_set(bad)
                with self.assertRaises(TypeError):
                    minhash_signature(bad)

    def test_bool_is_not_accepted_as_number(self):
        # bool は int として扱わず TypeError
        with self.assertRaises(TypeError):
            minhash_signature("東京", num_perm=True)
        with self.assertRaises(TypeError):
            minhash_signature("東京", seed=False)

    def test_signature_not_sequence_raises_type_error(self):
        # 署名は list か tuple のみ
        with self.assertRaises(TypeError):
            estimate_jaccard("12", "12")
        with self.assertRaises(TypeError):
            estimate_jaccard([1, 2], None)

    def test_signature_element_not_int_raises_type_error(self):
        # 要素が int でないと TypeError
        with self.assertRaises(TypeError):
            estimate_jaccard([1, "2"], [1, 2])
        with self.assertRaises(TypeError):
            estimate_jaccard([True], [1])


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 署名 と ジャッカード推定 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.署名, minhash_signature)
        self.assertIs(日本語.ジャッカード推定, estimate_jaccard)


if __name__ == "__main__":
    unittest.main()
