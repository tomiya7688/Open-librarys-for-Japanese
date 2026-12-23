"""jp_naive_bayes の単体テスト（unittest）。

期待値は、設計書の規則（n-gram・多項モデル・Laplace 平滑化・同点の順位・例外）から決めた値だけを書く。
"""

import math
import unittest

from jp_naive_bayes import NaiveBayes
import 日本語


# 2 つのラベルを明確に分けた学習データ（東京と大阪の地名）
_TEXTS = ["東京都庁", "東京タワー", "大阪城", "大阪府庁"]
_LABELS = ["東京", "東京", "大阪", "大阪"]


class TestSeparatedLabels(unittest.TestCase):
    """2 つのラベルを明確に分けたデータの分類のテスト。"""

    def setUp(self):
        # 各テストで同じ学習結果を使う
        self.model = NaiveBayes()
        self.model.fit(_TEXTS, _LABELS)

    def test_predicts_tokyo_for_tokyo_text(self):
        # 「東京」の 2-gram を持つ文章は「東京」になる
        self.assertEqual(self.model.predict("東京駅"), "東京")

    def test_predicts_osaka_for_osaka_text(self):
        # 「大阪」の 2-gram を持つ文章は「大阪」になる
        self.assertEqual(self.model.predict("大阪府"), "大阪")


class TestUnseenCharacters(unittest.TestCase):
    """語彙にない文字の扱い（平滑化と無視）のテスト。"""

    def test_all_unseen_text_uses_prior_and_tie_goes_to_lexical_first(self):
        # 両ラベルの文書数が同じなら、語彙にない文章は同点になり、辞書順で先の「大阪」になる
        model = NaiveBayes()
        model.fit(_TEXTS, _LABELS)
        self.assertEqual(model.predict("ああああ"), "大阪")

    def test_prior_decides_when_text_has_no_bigram(self):
        # 1 文字の文章には 2-gram が無いため、文書数の多い「東京」（2/3）が選ばれる
        model = NaiveBayes()
        model.fit(["東京都", "東京駅", "大阪府"], ["東京", "東京", "大阪"])
        self.assertEqual(model.predict("東"), "東京")

    def test_smoothing_gives_unseen_class_nonzero_score(self):
        # 「ab」は x でだけ出現する。y では未出現でも平滑化で 0 にならず、x が勝つ
        model = NaiveBayes()
        model.fit(["ab", "cd"], ["x", "y"])
        self.assertEqual(model.predict("ab"), "x")
        self.assertEqual(model.predict("cd"), "y")

    def test_unseen_ngrams_are_ignored(self):
        # 語彙外の 2-gram が混ざっても、既知の 2-gram だけで判断する
        model = NaiveBayes()
        model.fit(["ab", "cd"], ["x", "y"])
        self.assertEqual(model.predict("abzz"), "x")


class TestTieBreak(unittest.TestCase):
    """同点のときの順位のテスト。"""

    def test_equal_scores_pick_lexically_first_label(self):
        # 文書数も n-gram も同じ 2 ラベルは同点になり、辞書順で先の「a」になる
        model = NaiveBayes()
        model.fit(["ab", "ab"], ["b", "a"])
        self.assertEqual(model.predict("ab"), "a")


class TestRefit(unittest.TestCase):
    """再学習で前回の結果が置き換わることのテスト。"""

    def test_second_fit_replaces_first(self):
        # 2 回目の fit の結果だけが残り、前の「東京」のラベルは出なくなる
        model = NaiveBayes()
        model.fit(_TEXTS, _LABELS)
        model.fit(["ab", "cd"], ["x", "y"])
        self.assertEqual(model.predict("ab"), "x")


class TestOptions(unittest.TestCase):
    """n と alpha の指定のテスト。"""

    def test_n_equal_one_works_with_single_characters(self):
        # n=1 では 1 文字ごとにトークンになり、「東」で「東京」が選ばれる
        model = NaiveBayes(n=1)
        model.fit(["東京", "大阪"], ["東京", "大阪"])
        self.assertEqual(model.predict("東"), "東京")

    def test_default_values(self):
        # 既定は n=2、alpha=1.0 で動く（学習と分類が例外なく終わる）
        model = NaiveBayes()
        model.fit(_TEXTS, _LABELS)
        self.assertIn(model.predict("大阪"), ["東京", "大阪"])


class TestErrors(unittest.TestCase):
    """不正な引数の例外のテスト。"""

    def test_fit_length_mismatch_raises_value_error(self):
        # texts と labels の長さが違うと ValueError
        with self.assertRaises(ValueError):
            NaiveBayes().fit(["東京"], ["東京", "大阪"])

    def test_fit_empty_raises_value_error(self):
        # 空の学習データは ValueError
        with self.assertRaises(ValueError):
            NaiveBayes().fit([], [])

    def test_fit_non_list_raises_type_error(self):
        # tuple は list ではないため TypeError
        with self.assertRaises(TypeError):
            NaiveBayes().fit(("東京",), ("東京",))

    def test_fit_non_str_text_raises_type_error(self):
        # 文章の要素が str でないと TypeError
        with self.assertRaises(TypeError):
            NaiveBayes().fit([None], ["東京"])

    def test_fit_non_str_label_raises_type_error(self):
        # ラベルが str でないと TypeError
        with self.assertRaises(TypeError):
            NaiveBayes().fit(["東京"], [1])

    def test_fit_failure_keeps_previous_model(self):
        # 検査に失敗した fit は、既存の学習結果を変えない
        model = NaiveBayes()
        model.fit(_TEXTS, _LABELS)
        with self.assertRaises(ValueError):
            model.fit(["ab"], [])
        self.assertEqual(model.predict("東京駅"), "東京")

    def test_n_below_one_raises_value_error(self):
        # n が 1 未満は ValueError
        with self.assertRaises(ValueError):
            NaiveBayes(n=0)

    def test_n_float_raises_type_error(self):
        # n は整数でなければ TypeError
        with self.assertRaises(TypeError):
            NaiveBayes(n=2.0)

    def test_n_bool_raises_type_error(self):
        # bool は設定値として拒否する
        with self.assertRaises(TypeError):
            NaiveBayes(n=True)

    def test_alpha_zero_raises_value_error(self):
        # alpha が 0 は ValueError
        with self.assertRaises(ValueError):
            NaiveBayes(alpha=0)

    def test_alpha_negative_raises_value_error(self):
        # alpha が負は ValueError
        with self.assertRaises(ValueError):
            NaiveBayes(alpha=-1.0)

    def test_alpha_nan_raises_value_error(self):
        # alpha が NaN は有限でないため ValueError
        with self.assertRaises(ValueError):
            NaiveBayes(alpha=float("nan"))

    def test_alpha_infinite_raises_value_error(self):
        # alpha が無限大は ValueError
        with self.assertRaises(ValueError):
            NaiveBayes(alpha=math.inf)

    def test_alpha_str_raises_type_error(self):
        # alpha が str は TypeError
        with self.assertRaises(TypeError):
            NaiveBayes(alpha="1")

    def test_predict_before_fit_raises_value_error(self):
        # 学習していないモデルの predict は ValueError
        with self.assertRaises(ValueError):
            NaiveBayes().predict("東京")

    def test_predict_non_str_raises_type_error(self):
        # 分類する文章が str でないと TypeError
        model = NaiveBayes()
        model.fit(_TEXTS, _LABELS)
        with self.assertRaises(TypeError):
            model.predict(None)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名のテスト。"""

    def test_alias_is_same_class(self):
        # 日本語名は NaiveBayes と同じクラスオブジェクト
        self.assertIs(日本語.ナイーブベイズ, NaiveBayes)


if __name__ == "__main__":
    unittest.main()
