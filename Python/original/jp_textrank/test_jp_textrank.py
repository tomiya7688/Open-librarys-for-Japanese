"""jp_textrank の単体テスト（unittest）。

期待値は、設計書の規則（n-gram・窓の中の全ペアの辺・固定回数の反復・同点の順位）から手計算した値だけを書く。
"""

import unittest

from jp_textrank import rank_ngrams, top_keywords
import 日本語


class TestEmptyInput(unittest.TestCase):
    """空の入力の扱いのテスト。"""

    def test_empty_string_returns_empty_list(self):
        # 空文字は n-gram が無いので、空の list を返す
        self.assertEqual(rank_ngrams(""), [])

    def test_empty_string_top_keywords_returns_empty_list(self):
        # 空文字からはキーワードも取れない
        self.assertEqual(top_keywords(""), [])

    def test_shorter_than_n_returns_empty_list(self):
        # n = 2 に対して 1 文字しかない入力も、n-gram が無いので空の list
        self.assertEqual(rank_ngrams("東"), [])


class TestHandComputedScores(unittest.TestCase):
    """小さな例で手計算した値と照合するテスト。"""

    def test_triangle_scores_are_one(self):
        # "ABCD" の 2-gram は AB・BC・CD。window = 3 だと 3 つとも互いに結ばれる三角形になる。
        # 次数は全て 2 で対称なので、固定点は全節点 1.0 になる
        ranking = rank_ngrams("ABCD", n=2, window=3)
        self.assertEqual([g for g, _ in ranking], ["AB", "BC", "CD"])
        for _gram, score in ranking:
            self.assertAlmostEqual(score, 1.0, places=9)

    def test_path_scores_match_closed_form(self):
        # window = 2 だと AB-BC-CD の道になる。次数は AB と CD が 1、BC が 2。
        # 対称性より s(AB) = s(CD) = a、s(BC) = b とおくと、
        # a = 0.15 + 0.85 × b / 2、b = 0.15 + 0.85 × 2a の連立方程式の解は a = 57/74、b = 54/37
        ranking = rank_ngrams("ABCD", n=2, window=2, iterations=200)
        scores = dict(ranking)
        self.assertAlmostEqual(scores["BC"], 54 / 37, places=6)
        self.assertAlmostEqual(scores["AB"], 57 / 74, places=6)
        self.assertAlmostEqual(scores["CD"], 57 / 74, places=6)
        # 次数の多い BC が先頭になる
        self.assertEqual([g for g, _ in ranking], ["BC", "AB", "CD"])


class TestDeterminism(unittest.TestCase):
    """同じ入力で同じ順位になることのテスト。"""

    TEXT = "東京都庁の東京都知事と都議会の議会事務局"

    def test_same_input_gives_same_ranking(self):
        # 同じ引数で 2 回呼んだ結果が完全に一致する
        first = rank_ngrams(self.TEXT)
        second = rank_ngrams(self.TEXT)
        self.assertEqual(first, second)

    def test_ties_are_ordered_by_dictionary_order(self):
        # damping = 0 にすると全節点のスコアは 1.0 - 0 = 1.0 で、同点になる。
        # 同点は n-gram の辞書順に並ぶ
        ranking = rank_ngrams("ABCD", n=2, window=3, damping=0.0)
        self.assertEqual([g for g, _ in ranking], ["AB", "BC", "CD"])

    def test_top_keywords_matches_ranking_prefix(self):
        # top_keywords は rank_ngrams の先頭 k 件の n-gram と一致する
        ranking = rank_ngrams(self.TEXT, n=2, window=3)
        expected = [g for g, _ in ranking[:4]]
        self.assertEqual(top_keywords(self.TEXT, k=4, n=2, window=3), expected)

    def test_top_keywords_zero_returns_empty_list(self):
        # k = 0 のときは候補があっても空の list
        self.assertEqual(top_keywords(self.TEXT, k=0), [])


class TestIterationStability(unittest.TestCase):
    """反復回数を増やしても順位が安定することのテスト。"""

    TEXT = "東京都庁の東京都知事と都議会の議会事務局"

    def test_order_is_stable_across_iteration_counts(self):
        # 反復回数を 20・50・200 と増やしても、順位（n-gram の並び）は変わらない
        orders = []
        for iterations in (20, 50, 200):
            ranking = rank_ngrams(self.TEXT, iterations=iterations)
            orders.append([g for g, _ in ranking])
        self.assertEqual(orders[0], orders[1])
        self.assertEqual(orders[1], orders[2])

    def test_scores_converge_for_large_iterations(self):
        # 200 回と 400 回のスコアはほぼ一致する（固定回数の打ち切りで値が落ち着いている）
        at_200 = dict(rank_ngrams(self.TEXT, iterations=200))
        at_400 = dict(rank_ngrams(self.TEXT, iterations=400))
        for gram, score in at_200.items():
            self.assertAlmostEqual(score, at_400[gram], places=6)


class TestValueErrors(unittest.TestCase):
    """範囲外の引数が ValueError になることのテスト。"""

    def test_damping_above_one_raises(self):
        # damping が 1 より大きい
        with self.assertRaises(ValueError):
            rank_ngrams("東京都庁", damping=1.5)

    def test_damping_below_zero_raises(self):
        # damping が 0 より小さい
        with self.assertRaises(ValueError):
            rank_ngrams("東京都庁", damping=-0.1)

    def test_window_below_one_raises(self):
        # window が 0
        with self.assertRaises(ValueError):
            rank_ngrams("東京都庁", window=0)

    def test_iterations_below_one_raises(self):
        # iterations が 0
        with self.assertRaises(ValueError):
            rank_ngrams("東京都庁", iterations=0)

    def test_range_error_raised_even_for_empty_text(self):
        # 空の入力でも、範囲外の引数は ValueError になる
        with self.assertRaises(ValueError):
            rank_ngrams("", damping=2.0)

    def test_negative_k_raises(self):
        # k が負の値
        with self.assertRaises(ValueError):
            top_keywords("東京都庁", k=-1)


class TestTypeErrors(unittest.TestCase):
    """str 以外の入力が TypeError になることのテスト。"""

    def test_non_string_text_raises(self):
        # None は文字列ではない
        with self.assertRaises(TypeError):
            rank_ngrams(None)

    def test_bytes_text_raises(self):
        # bytes は str ではない
        with self.assertRaises(TypeError):
            top_keywords(b"abc")


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_alias_is_same_function_object(self):
        # 日本語の別名は英語名と同一のオブジェクト
        self.assertIs(日本語.文字n_gram順位, rank_ngrams)
        self.assertIs(日本語.上位_キーワード, top_keywords)


if __name__ == "__main__":
    unittest.main()
