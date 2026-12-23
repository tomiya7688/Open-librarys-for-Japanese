"""jp_tfidf の単体テスト（unittest）。

期待値は、設計書の規則（tf = 1 + log、idf = log(N / df) + 1、空ベクトルの扱い、ValueError）から手計算した値だけを書く。
"""

import math
import unittest

from jp_tfidf import cosine_similarity, tfidf_vectors
import 日本語


class TestEmptyInput(unittest.TestCase):
    """空の documents と空のベクトルの扱いのテスト。"""

    def test_empty_documents_returns_empty_list(self):
        # 文書が無いときは空の list を返す
        self.assertEqual(tfidf_vectors([]), [])

    def test_short_document_gives_empty_vector(self):
        # 2 文字未満の文書には 2-gram が無いので空の dict になる
        self.assertEqual(tfidf_vectors(["東", ""]), [{}, {}])

    def test_cosine_with_empty_vector_is_zero(self):
        # 空のベクトルとの類似度は 0.0
        self.assertEqual(cosine_similarity({}, {"東京": 1.0}), 0.0)
        self.assertEqual(cosine_similarity({"東京": 1.0}, {}), 0.0)
        self.assertEqual(cosine_similarity({}, {}), 0.0)


class TestCosineSimilarity(unittest.TestCase):
    """コサイン類似度の値のテスト。"""

    def test_same_document_gives_one(self):
        # 同じ文書同士の類似度は 1.0
        vectors = tfidf_vectors(["東京都庁", "東京都庁"])
        self.assertAlmostEqual(cosine_similarity(vectors[0], vectors[1]), 1.0)

    def test_no_common_ngram_gives_zero(self):
        # 共通の n-gram が無い文書の類似度は 0.0
        vectors = tfidf_vectors(["東京都庁", "大阪府庁"])
        self.assertEqual(cosine_similarity(vectors[0], vectors[1]), 0.0)

    def test_partial_overlap_is_between_zero_and_one(self):
        # 一部だけ共通する文書の類似度は 0.0 より大きく 1.0 より小さい
        vectors = tfidf_vectors(["東京都庁", "東京駅"])
        value = cosine_similarity(vectors[0], vectors[1])
        self.assertGreater(value, 0.0)
        self.assertLess(value, 1.0)

    def test_symmetric(self):
        # 引数の順番を入れ替えても同じ値になる
        vectors = tfidf_vectors(["東京都庁", "東京駅", "大阪府庁"])
        self.assertAlmostEqual(
            cosine_similarity(vectors[0], vectors[1]),
            cosine_similarity(vectors[1], vectors[0]),
        )


class TestTfidfWeight(unittest.TestCase):
    """TF-IDF の重みの式のテスト。"""

    def test_weight_follows_log_tf_and_idf(self):
        # n=1、文書 ["aa", "b"]。"a" は出現 2 回、df=1、N=2
        # tf = 1 + log(2)、idf = log(2 / 1) + 1
        vectors = tfidf_vectors(["aa", "b"], n=1)
        expected = (1.0 + math.log(2)) * (math.log(2) + 1.0)
        self.assertAlmostEqual(vectors[0]["a"], expected)
        # "b" は 1 文書だけに含まれ、出現 1 回なので tf = 1
        self.assertAlmostEqual(vectors[1]["b"], math.log(2) + 1.0)

    def test_term_in_all_documents_has_idf_one(self):
        # 全文書に含まれる n-gram は idf = log(1) + 1 = 1.0 になる
        vectors = tfidf_vectors(["東京都", "東京駅"])
        self.assertAlmostEqual(vectors[0]["東京"], 1.0)
        self.assertAlmostEqual(vectors[1]["東京"], 1.0)

    def test_default_n_is_two(self):
        # 既定の n は 2。"東京都" の 2-gram は "東京" と "京都"
        vectors = tfidf_vectors(["東京都"])
        self.assertEqual(set(vectors[0].keys()), {"東京", "京都"})


class TestArgumentErrors(unittest.TestCase):
    """引数の型と範囲の検査のテスト。"""

    def test_n_less_than_one_raises_value_error(self):
        # n が 1 未満なら ValueError
        with self.assertRaises(ValueError):
            tfidf_vectors(["東京"], n=0)
        with self.assertRaises(ValueError):
            tfidf_vectors(["東京"], n=-1)

    def test_n_bool_or_non_int_raises_type_error(self):
        # bool や文字列の n は TypeError
        with self.assertRaises(TypeError):
            tfidf_vectors(["東京"], n=True)
        with self.assertRaises(TypeError):
            tfidf_vectors(["東京"], n="2")

    def test_documents_not_list_raises_type_error(self):
        # list 以外の documents は TypeError
        with self.assertRaises(TypeError):
            tfidf_vectors(("東京",))

    def test_non_str_document_raises_type_error(self):
        # 要素が str でないと TypeError
        with self.assertRaises(TypeError):
            tfidf_vectors(["東京", None])

    def test_cosine_non_dict_raises_type_error(self):
        # dict でないベクトルは TypeError
        with self.assertRaises(TypeError):
            cosine_similarity([1.0], {"東京": 1.0})

    def test_cosine_bool_weight_raises_type_error(self):
        # bool の値は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            cosine_similarity({"東京": True}, {"東京": 1.0})


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が同じ関数を指すことのテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.TFIDFベクトル, tfidf_vectors)
        self.assertIs(日本語.コサイン類似度, cosine_similarity)


if __name__ == "__main__":
    unittest.main()
