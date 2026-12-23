"""jp_rake の単体テストです。標準ライブラリの unittest だけを使います。"""

import unittest

import jp_rake
import 日本語


class CandidatePhrasesTest(unittest.TestCase):
    """candidate_phrases の振る舞いを確認するテストです。"""

    def test_split_by_stopwords_and_punctuation(self):
        # 英語の例: is が停止語、. が句読点。重複は初出の順に除く
        text = "machine learning is fun. deep learning is hard. machine learning"
        self.assertEqual(
            jp_rake.candidate_phrases(text, {"is"}),
            ["machine learning", "fun", "deep learning", "hard"],
        )

    def test_japanese_split_by_stopwords(self):
        # 日本語は分かち書きせず、停止語（の・と）と句点で区切る
        text = "東京の天気と大阪の天気。"
        self.assertEqual(
            jp_rake.candidate_phrases(text, {"の", "と"}),
            ["東京", "天気", "大阪"],
        )

    def test_ascii_stopword_matches_whole_word_only(self):
        # a は cat の中では一致せず、単独の a だけが停止語になる
        self.assertEqual(
            jp_rake.candidate_phrases("cat and a dog", {"a", "and"}),
            ["cat", "dog"],
        )

    def test_only_stopwords_gives_empty(self):
        # 停止語だけの文章は空の結果になる
        self.assertEqual(jp_rake.candidate_phrases("の と が", {"の", "と", "が"}), [])

    def test_empty_text_gives_empty(self):
        self.assertEqual(jp_rake.candidate_phrases("", {"の"}), [])

    def test_duplicates_are_removed(self):
        self.assertEqual(jp_rake.candidate_phrases("a b. a b.", set()), ["a b"])

    def test_max_len_drops_longer_phrases(self):
        # 4語の句は max_len=3 では捨て、max_len=4 では残す
        text = "alpha beta gamma delta. one"
        self.assertEqual(jp_rake.candidate_phrases(text, set(), max_len=3), ["one"])
        self.assertEqual(
            jp_rake.candidate_phrases(text, set(), max_len=4),
            ["alpha beta gamma delta", "one"],
        )

    def test_list_stopwords_are_accepted(self):
        self.assertEqual(
            jp_rake.candidate_phrases("東京の天気", ["の"]),
            ["東京", "天気"],
        )


class RakeScoreTest(unittest.TestCase):
    """rake のスコアと順位を確認するテストです。"""

    def test_known_small_example_order(self):
        # 計算例:
        #   deg/freq: machine=4/2=2, learning=6/3=2, deep=2/1=2, fun=1, hard=1
        #   句のスコア: "machine learning"=4, "deep learning"=4, "fun"=1, "hard"=1
        #   同点（4）は辞書順で "deep learning" が先
        text = "machine learning is fun. deep learning is hard. machine learning"
        self.assertEqual(
            jp_rake.rake(text, {"is"}),
            [
                ("deep learning", 4.0),
                ("machine learning", 4.0),
                ("fun", 1.0),
                ("hard", 1.0),
            ],
        )

    def test_japanese_example_ties_use_dictionary_order(self):
        # 東京・天気・大阪はいずれも deg/freq が 1 で、同点は辞書順（大阪、天気、東京）
        self.assertEqual(
            jp_rake.rake("東京の天気と大阪の天気。", {"の", "と"}),
            [("大阪", 1.0), ("天気", 1.0), ("東京", 1.0)],
        )

    def test_scores_are_floats(self):
        result = jp_rake.rake("red apple. green apple", set())
        self.assertTrue(result)
        for phrase, score in result:
            self.assertIsInstance(phrase, str)
            self.assertIsInstance(score, float)

    def test_only_stopwords_gives_empty(self):
        self.assertEqual(jp_rake.rake("の と が", {"の", "と", "が"}), [])

    def test_empty_text_gives_empty(self):
        self.assertEqual(jp_rake.rake("", set()), [])

    def test_list_and_set_stopwords_give_same_result(self):
        text = "machine learning is fun. deep learning is hard."
        self.assertEqual(
            jp_rake.rake(text, ["is"]),
            jp_rake.rake(text, {"is"}),
        )


class ArgumentErrorTest(unittest.TestCase):
    """引数の例外を確認するテストです。"""

    def test_max_len_below_one_is_value_error(self):
        for bad in (0, -1):
            with self.subTest(max_len=bad):
                with self.assertRaises(ValueError):
                    jp_rake.rake("a b", set(), max_len=bad)
                with self.assertRaises(ValueError):
                    jp_rake.candidate_phrases("a b", set(), max_len=bad)

    def test_single_str_stopwords_is_type_error(self):
        with self.assertRaises(TypeError):
            jp_rake.rake("a b", "the")
        with self.assertRaises(TypeError):
            jp_rake.candidate_phrases("a b", "the")

    def test_non_str_stopword_is_type_error(self):
        with self.assertRaises(TypeError):
            jp_rake.rake("a b", {1})

    def test_non_str_text_is_type_error(self):
        with self.assertRaises(TypeError):
            jp_rake.rake(None, set())
        with self.assertRaises(TypeError):
            jp_rake.candidate_phrases(123, set())

    def test_non_int_max_len_is_type_error(self):
        with self.assertRaises(TypeError):
            jp_rake.rake("a b", set(), max_len="3")
        with self.assertRaises(TypeError):
            jp_rake.candidate_phrases("a b", set(), max_len=2.0)


class JapaneseAliasTest(unittest.TestCase):
    """日本語の別名が英語名と同じ関数オブジェクトを指すことを確認するテストです。"""

    def test_aliases_are_same_function_objects(self):
        self.assertIs(日本語.キーワード抽出, jp_rake.rake)
        self.assertIs(日本語.候補語句, jp_rake.candidate_phrases)

    def test_alias_names_are_identifiers(self):
        for name in ("キーワード抽出", "候補語句"):
            with self.subTest(name=name):
                self.assertTrue(name.isidentifier())


if __name__ == "__main__":
    unittest.main()
