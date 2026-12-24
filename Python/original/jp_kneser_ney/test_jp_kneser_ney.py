"""jp_kneser_ney の単体テスト（unittest）。

期待値は、設計書の規則（interpolated Kneser-Ney の式・開始記号・継続数）から手計算した値だけを書く。
"""

import math
import unittest

from jp_kneser_ney import KneserNeyModel, perplexity
import 日本語


class TestExactValues(unittest.TestCase):
    """小さな例で手計算した確率のテスト。"""

    def test_unigram_continuation_probability(self):
        # order=1, "aab"。継続数は a が 1（a の直前の a）、b が 1（a の直前の a）。
        # P(a) = (1 - 0.75) / 2 + 0.75 * 2 / 2 * (1 / 3) = 0.375。未知は 0.25
        model = KneserNeyModel(order=1, discount=0.75).fit("aab")
        self.assertAlmostEqual(model.prob("", "a"), 0.375)
        self.assertAlmostEqual(model.prob("", "b"), 0.375)
        self.assertAlmostEqual(model.prob("", "z"), 0.25)

    def test_bigram_seen_context(self):
        # order=2, "aab", discount=0.75。文脈 a の後の a は生の数 1、文脈 a の合計 2、種類数 2。
        # 低次数の値は 0.375。P = 0.25 / 2 + 0.75 * 2 / 2 * 0.375 = 0.40625
        model = KneserNeyModel(order=2, discount=0.75).fit("aab")
        self.assertAlmostEqual(model.prob("a", "a"), 0.40625)
        self.assertAlmostEqual(model.prob("a", "b"), 0.40625)

    def test_bigram_unseen_pair_uses_lower_order(self):
        # 文脈 a の後の未知の文字 z は、生の数が 0 なので 0.75 * 0.25 = 0.1875
        model = KneserNeyModel(order=2, discount=0.75).fit("aab")
        self.assertAlmostEqual(model.prob("a", "z"), 0.1875)

    def test_unseen_context_backs_off(self):
        # 学習に無い文脈 b では、低次数の値 0.375 をそのまま使う
        model = KneserNeyModel(order=2, discount=0.75).fit("aab")
        self.assertAlmostEqual(model.prob("b", "a"), 0.375)

    def test_start_context_uses_boundary_symbol(self):
        # 文脈が空のとき、開始記号を文脈にする。P(a|開始) = 0.25 + 0.75 * 0.375 = 0.53125
        model = KneserNeyModel(order=2, discount=0.75).fit("aab")
        self.assertAlmostEqual(model.prob("", "a"), 0.53125)


class TestProbabilitySum(unittest.TestCase):
    """確率の総和のテスト。"""

    def test_sum_is_one_over_vocabulary_and_one_unseen_char(self):
        # 学習に現れた文字と未知の文字 1 種類の確率の合計は、どの文脈でも 1 になる
        text = "東京都庁の東京タワーは東京にある"
        for order in (1, 2, 3):
            model = KneserNeyModel(order=order, discount=0.6).fit(text)
            vocab = sorted(set(text))
            for context in ["", "東", "京都", "大阪", "東京都庁"]:
                total = sum(model.prob(context, char) for char in vocab)
                total += model.prob(context, "@")
                self.assertAlmostEqual(total, 1.0, places=9)

    def test_unseen_char_is_positive(self):
        # 学習に無い文字の確率は 0 にならない
        model = KneserNeyModel(order=3).fit("東京都庁")
        self.assertGreater(model.prob("東京", "@"), 0.0)
        self.assertGreater(model.prob("", "@"), 0.0)

    def test_probability_is_float(self):
        # 戻り値は float
        model = KneserNeyModel().fit("東京")
        self.assertIsInstance(model.prob("東", "京"), float)


class TestContextLength(unittest.TestCase):
    """文脈の長さの扱いのテスト。"""

    def test_long_context_uses_last_characters(self):
        # 次数 2 では末尾 1 文字だけを使う。前の文字が違っても結果は同じ
        model = KneserNeyModel(order=2).fit("東京都庁")
        self.assertEqual(model.prob("大阪京", "都"), model.prob("京", "都"))


class TestPerplexity(unittest.TestCase):
    """perplexity のテスト。"""

    def test_matches_product_of_probabilities(self):
        # "aab" を order=2 のモデルで読むときの確率の積から求めた値と一致する
        model = KneserNeyModel(order=2, discount=0.75).fit("aab")
        expected = (0.53125 * 0.40625 * 0.40625) ** (-1.0 / 3.0)
        self.assertAlmostEqual(perplexity(model, "aab"), expected)

    def test_returns_float_at_least_one(self):
        # 戻り値は 1 以上の float
        model = KneserNeyModel().fit("東京都庁")
        value = perplexity(model, "東京")
        self.assertIsInstance(value, float)
        self.assertGreaterEqual(value, 1.0)

    def test_unseen_text_is_finite(self):
        # 学習に無い文字を含んでも、有限の値になる
        model = KneserNeyModel().fit("東京都庁")
        self.assertTrue(math.isfinite(perplexity(model, "大阪")))


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名のテスト。"""

    def test_aliases_point_to_same_objects(self):
        # 別名は同じクラス・同じ関数を指す
        self.assertIs(日本語.平滑化モデル, KneserNeyModel)
        self.assertIs(日本語.複雑さ, perplexity)


class TestArgumentChecks(unittest.TestCase):
    """引数の検査のテスト。"""

    def test_bool_order_is_type_error(self):
        # bool は次数として受け付けない
        with self.assertRaises(TypeError):
            KneserNeyModel(order=True)

    def test_float_order_is_type_error(self):
        # float は次数として受け付けない
        with self.assertRaises(TypeError):
            KneserNeyModel(order=2.0)

    def test_order_below_one_is_value_error(self):
        # 次数は 1 以上
        with self.assertRaises(ValueError):
            KneserNeyModel(order=0)

    def test_bool_discount_is_type_error(self):
        # bool は割引の値として受け付けない
        with self.assertRaises(TypeError):
            KneserNeyModel(discount=True)

    def test_discount_out_of_range_is_value_error(self):
        # 割引は 0 より大きく 1 未満
        for value in (0, 1, -0.5, 1.5, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                KneserNeyModel(discount=value)

    def test_fit_requires_str(self):
        # text は str
        with self.assertRaises(TypeError):
            KneserNeyModel().fit(None)

    def test_fit_rejects_empty_text(self):
        # 空の text は学習できない
        with self.assertRaises(ValueError):
            KneserNeyModel().fit("")

    def test_prob_before_fit_is_runtime_error(self):
        # fit の前に prob を呼ぶと RuntimeError
        with self.assertRaises(RuntimeError):
            KneserNeyModel().prob("", "a")

    def test_prob_char_must_be_one_character(self):
        # char は長さ 1 の str
        model = KneserNeyModel().fit("東京")
        with self.assertRaises(TypeError):
            model.prob("", 1)
        with self.assertRaises(ValueError):
            model.prob("", "東京")

    def test_perplexity_requires_model(self):
        # model は KneserNeyModel
        with self.assertRaises(TypeError):
            perplexity("東京", "東京")


if __name__ == "__main__":
    unittest.main()
