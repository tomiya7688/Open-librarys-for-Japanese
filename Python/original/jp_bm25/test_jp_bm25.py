"""jp_bm25 の単体テスト（unittest）。

期待値は、設計書の規則（2-gram・IDF の式・BM25 の式・同点の順位）から手計算した値だけを書く。
"""

import math
import unittest

from jp_bm25 import _idf, bm25_scores, rank_documents
import 日本語


class TestEmptyDocuments(unittest.TestCase):
    """空の documents の扱いのテスト。"""

    def test_bm25_scores_returns_empty_list(self):
        # 文書が無いときは空の list を返す
        self.assertEqual(bm25_scores("東京", []), [])

    def test_rank_documents_returns_empty_list(self):
        # 文書が無いときは順位も空の list を返す
        self.assertEqual(rank_documents("東京", []), [])


class TestMatchingScore(unittest.TestCase):
    """問い合わせの 2-gram を持つ文書のスコアのテスト。"""

    def test_document_with_query_bigram_scores_higher(self):
        # 「東京」を含む文書の方が、含まない文書より高いスコアになる
        scores = bm25_scores("東京", ["東京都庁", "大阪府庁"])
        self.assertGreater(scores[0], scores[1])

    def test_document_without_query_bigram_scores_zero(self):
        # 問い合わせの 2-gram を全く持たない文書のスコアは 0.0 になる
        scores = bm25_scores("東京", ["東京都", "大阪府"])
        self.assertEqual(scores[1], 0.0)

    def test_exact_value_for_two_documents(self):
        # N=2, n=1 なので IDF は ln(2)。文書 0 は tf=1, 文書長 2, 平均 2 なので
        # スコアは ln(2) * 1 * 2.5 / (1 + 1.5) = ln(2)
        scores = bm25_scores("東京", ["東京都", "大阪府"])
        self.assertAlmostEqual(scores[0], math.log(2))


class TestIdfPositive(unittest.TestCase):
    """同じ文書を複数入れたときの IDF が正になることのテスト。"""

    def test_idf_is_positive_when_term_in_all_documents(self):
        # 全文書に含まれる（n == N）場合も、+1 を含む式のため IDF は正になる
        self.assertGreater(_idf(3, 3), 0)

    def test_idf_matches_formula(self):
        # ln((N - n + 0.5) / (n + 0.5) + 1) と一致する
        self.assertAlmostEqual(_idf(3, 3), math.log(0.5 / 3.5 + 1))

    def test_duplicated_documents_have_positive_scores(self):
        # 同じ文書を 3 つ入れても、一致する文書のスコアは正になる
        scores = bm25_scores("東京", ["東京都"] * 3)
        for score in scores:
            self.assertGreater(score, 0)


class TestParameterRange(unittest.TestCase):
    """k1 と b の範囲外が ValueError になることのテスト。"""

    def test_k1_negative_raises_value_error(self):
        # k1 は 0 以上。負の値は ValueError
        with self.assertRaises(ValueError):
            bm25_scores("東京", ["東京都"], k1=-0.1)

    def test_k1_nan_raises_value_error(self):
        # NaN は有限でないため ValueError
        with self.assertRaises(ValueError):
            bm25_scores("東京", ["東京都"], k1=float("nan"))

    def test_k1_infinite_raises_value_error(self):
        # 無限大は有限でないため ValueError
        with self.assertRaises(ValueError):
            rank_documents("東京", ["東京都"], k1=float("inf"))

    def test_b_below_zero_raises_value_error(self):
        # b は 0.0 未満で ValueError
        with self.assertRaises(ValueError):
            bm25_scores("東京", ["東京都"], b=-0.01)

    def test_b_above_one_raises_value_error(self):
        # b は 1.0 より大きいと ValueError
        with self.assertRaises(ValueError):
            rank_documents("東京", ["東京都"], b=1.01)

    def test_b_nan_raises_value_error(self):
        # NaN は範囲に入らないので ValueError
        with self.assertRaises(ValueError):
            bm25_scores("東京", ["東京都"], b=float("nan"))

    def test_boundary_values_are_accepted(self):
        # k1=0, b=0.0 と b=1.0 は範囲内なので例外にならない
        bm25_scores("東京", ["東京都"], k1=0, b=0.0)
        bm25_scores("東京", ["東京都"], k1=0, b=1.0)


class TestTieOrder(unittest.TestCase):
    """同点の順位が文書の番号順になることのテスト。"""

    def test_equal_scores_keep_document_order(self):
        # 文書 0 と文書 2 は同じスコアなので、番号の小さい 0 が先になる
        ranking = rank_documents("東京", ["東京", "大阪", "東京"])
        self.assertEqual([index for index, _ in ranking], [0, 2, 1])

    def test_all_zero_scores_keep_document_order(self):
        # 全文書が 0.0 のときも、番号の小さい順に並ぶ
        ranking = rank_documents("東京", ["大阪", "名古屋"])
        self.assertEqual(ranking, [(0, 0.0), (1, 0.0)])

    def test_higher_score_comes_first(self):
        # スコアが高い文書が先に来る
        ranking = rank_documents("東京", ["大阪", "東京都庁"])
        self.assertEqual(ranking[0][0], 1)


class TestShortQuery(unittest.TestCase):
    """1 文字以下の問い合わせのテスト。"""

    def test_single_character_query_scores_all_zero(self):
        # 1 文字の問い合わせは 2-gram が無いので全文書 0.0
        self.assertEqual(bm25_scores("東", ["東京都", "東京"]), [0.0, 0.0])

    def test_empty_query_scores_all_zero(self):
        # 空の問い合わせも全文書 0.0
        self.assertEqual(bm25_scores("", ["東京都"]), [0.0])


class TestTypeError(unittest.TestCase):
    """型違いが TypeError になることのテスト。"""

    def test_query_not_str_raises_type_error(self):
        # query は str のみ
        for bad in (None, 1, "東京".encode("utf-8")):
            with self.subTest(query=bad):
                with self.assertRaises(TypeError):
                    bm25_scores(bad, ["東京都"])

    def test_documents_not_list_raises_type_error(self):
        # documents は list のみ（str や tuple は拒否する）
        for bad in ("東京都", ("東京都",)):
            with self.subTest(documents=bad):
                with self.assertRaises(TypeError):
                    rank_documents("東京", bad)

    def test_document_element_not_str_raises_type_error(self):
        # 要素が str でないと TypeError
        with self.assertRaises(TypeError):
            bm25_scores("東京", ["東京都", 1])
        with self.assertRaises(TypeError):
            rank_documents("東京", ["東京都".encode("utf-8")])

    def test_bool_is_not_accepted_as_number(self):
        # bool は int として扱わず TypeError
        with self.assertRaises(TypeError):
            bm25_scores("東京", ["東京都"], k1=True)
        with self.assertRaises(TypeError):
            rank_documents("東京", ["東京都"], b=False)

    def test_non_number_parameters_raise_type_error(self):
        # 文字列や None の k1・b は TypeError
        with self.assertRaises(TypeError):
            bm25_scores("東京", ["東京都"], k1="1.5")
        with self.assertRaises(TypeError):
            rank_documents("東京", ["東京都"], b=None)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # BM25スコア と 文書順位 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.BM25スコア, bm25_scores)
        self.assertIs(日本語.文書順位, rank_documents)


if __name__ == "__main__":
    unittest.main()
