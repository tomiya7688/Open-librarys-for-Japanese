"""jp_char_lm の単体テスト（unittest）。

期待値は、設計書の規則（文頭・文末の記号、補間 Kneser-Ney の式、一様分布との補間、ValueError）から
手計算した値と、確率の総和が 1 になることだけを書く。
"""

import itertools
import math
import unittest

from jp_char_lm import CharLM
import 日本語


class TestArgumentValidation(unittest.TestCase):
    """コンストラクタの引数の検査のテスト。"""

    def test_order_below_one_raises_value_error(self):
        # order が 1 未満は ValueError
        with self.assertRaises(ValueError):
            CharLM(order=0)

    def test_order_not_int_raises_type_error(self):
        # order が int でない（float を含む）は TypeError
        with self.assertRaises(TypeError):
            CharLM(order=1.5)

    def test_order_bool_raises_type_error(self):
        # bool は int の部分類だが、フラグとして渡した誤りを防ぐため TypeError
        with self.assertRaises(TypeError):
            CharLM(order=True)

    def test_discount_above_one_raises_value_error(self):
        # discount が 1 を超えたら ValueError
        with self.assertRaises(ValueError):
            CharLM(discount=1.1)

    def test_discount_negative_raises_value_error(self):
        # discount が負なら ValueError
        with self.assertRaises(ValueError):
            CharLM(discount=-0.1)

    def test_discount_nan_raises_value_error(self):
        # NaN は範囲の比較が偽になるため、有限性の検査で ValueError
        with self.assertRaises(ValueError):
            CharLM(discount=float("nan"))

    def test_discount_bool_raises_type_error(self):
        # bool の discount は TypeError
        with self.assertRaises(TypeError):
            CharLM(discount=False)

    def test_discount_bounds_are_accepted(self):
        # 0 と 1 はどちらも有効な範囲に含まれる
        CharLM(discount=0)
        CharLM(discount=1)


class TestFitAndPerplexityErrors(unittest.TestCase):
    """fit と perplexity の不正な呼び出しのテスト。"""

    def test_perplexity_before_fit_raises_value_error(self):
        # 学習前の perplexity は ValueError
        with self.assertRaises(ValueError):
            CharLM().perplexity("東京")

    def test_fit_with_single_str_raises_type_error(self):
        # 1 文だけの str を渡すと 1 文字ずつ読んでしまうため TypeError
        with self.assertRaises(TypeError):
            CharLM().fit("東京")

    def test_fit_with_non_str_element_raises_type_error(self):
        # 要素に str 以外があれば TypeError
        with self.assertRaises(TypeError):
            CharLM().fit(["東京", None])

    def test_fit_with_empty_list_raises_value_error(self):
        # 学習データが空なら ValueError
        with self.assertRaises(ValueError):
            CharLM().fit([])

    def test_perplexity_with_non_str_raises_type_error(self):
        # 学習後でも、str 以外の引数は TypeError
        model = CharLM()
        model.fit(["東京"])
        with self.assertRaises(TypeError):
            model.perplexity(None)


class TestPerplexityOrdering(unittest.TestCase):
    """学習データと未学習の文の困惑度の大小関係のテスト。"""

    def test_training_sentence_has_lower_perplexity_than_unseen(self):
        # 学習した文は、学習していない文字を含む文より困惑度が小さい
        model = CharLM(order=3)
        model.fit(["東京都庁", "大阪府庁"])
        seen = model.perplexity("東京都庁")
        unseen = model.perplexity("北海道")
        self.assertLess(seen, unseen)

    def test_perplexity_is_positive(self):
        # 困惑度は正の float になる（空文字も有効）
        model = CharLM()
        model.fit(["東京"])
        self.assertGreater(model.perplexity(""), 0)


class TestExactValue(unittest.TestCase):
    """小さな例で、手計算の値と一致することのテスト。"""

    def test_order_one_matches_hand_calculation(self):
        # order 1、discount 0.75、学習文 "aa" は記号 a が 2 回、文末 </s> が 1 回
        # 語彙は {a, </s>} で V = 2。P(a) = (2 - 0.75) / 3 + 0.75 * 2 / 3 * (1 / 2) = 2/3
        # P(</s>) = (1 - 0.75) / 3 + 0.25 = 1/3。"a" の予測は a と </s> の 2 回
        # 困惑度は exp(-(ln(2/3) + ln(1/3)) / 2) = sqrt(9/2)
        model = CharLM(order=1, discount=0.75)
        model.fit(["aa"])
        self.assertAlmostEqual(model.perplexity("a"), math.sqrt(9 / 2))


class TestProbabilitySum(unittest.TestCase):
    """小さな語彙で、確率の総和が 1 になることのテスト。"""

    def _check_sums_to_one(self, order, discount, sentences):
        # 語彙上の確率の総和が、任意の文脈で 1 に近いことを確かめる
        model = CharLM(order=order, discount=discount)
        model.fit(sentences)
        vocab = self._vocab_of(model)
        # 語彙サイズは学習データから決まる値と一致する
        self.assertEqual(len(vocab), model._vocab_size)
        # 文頭記号と未学習の文字も含めた文脈を全部試す
        symbols = vocab + ["<s>", "c"]
        for context in itertools.product(symbols, repeat=order - 1):
            total = sum(model._prob(tuple(context), word) for word in vocab)
            self.assertAlmostEqual(total, 1.0, places=9)

    def _vocab_of(self, model):
        # 最上位の次数ではなく、文字 1-gram の辞書から語彙を取り出す
        return sorted({word for (_context, word) in model._counts[1]} | {"</s>"})

    def test_order_two_sums_to_one(self):
        # order 2 で、どの文脈でも語彙上の確率の総和が 1 になる
        self._check_sums_to_one(2, 0.75, ["abab", "ba"])

    def test_order_three_sums_to_one(self):
        # order 3（継続数を使う下位次数を含む）でも総和が 1 になる
        self._check_sums_to_one(3, 0.75, ["abab", "ba"])

    def test_discount_zero_and_one_sum_to_one(self):
        # 割引の両端（0 と 1）でも総和が 1 になる
        self._check_sums_to_one(3, 0.0, ["abab", "ba"])
        self._check_sums_to_one(3, 1.0, ["abab", "ba"])


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名が同じクラスを指すことのテスト。"""

    def test_alias_is_same_class(self):
        # 文字言語モデル は CharLM と同じオブジェクト
        self.assertIs(日本語.文字言語モデル, CharLM)


if __name__ == "__main__":
    unittest.main()
