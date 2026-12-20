"""jp_sentence_split の単体テスト（unittest）。

期待値は、設計書の区切りの規則（句点・感嘆符・疑問符、かぎ括弧の中では区切らない）から手計算した値だけを書く。
"""

import unittest

from jp_sentence_split import split_sentences
import 日本語


class TestSplitBasic(unittest.TestCase):
    """句点による基本的な分割を確かめるテスト。"""

    def test_two_sentences_by_period(self):
        # 「。」の後で 2 文に分かれる
        self.assertEqual(
            split_sentences("今日は晴れです。明日は雨です。"),
            ["今日は晴れです。", "明日は雨です。"],
        )

    def test_exclamation_and_question(self):
        # 全角の「！」「？」でも区切られる
        self.assertEqual(
            split_sentences("すごい！本当？そうです。"),
            ["すごい！", "本当？", "そうです。"],
        )

    def test_halfwidth_exclamation_and_question(self):
        # 半角の「!」「?」でも区切られる
        self.assertEqual(split_sentences("Hi!Yes?OK."), ["Hi!", "Yes?", "OK."])

    def test_no_separator_is_one_sentence(self):
        # 区切りの記号がなければ、全体が 1 文になる
        self.assertEqual(split_sentences("区切りのない文"), ["区切りのない文"])


class TestSplitBrackets(unittest.TestCase):
    """括弧の中では区切らないことを確かめるテスト。"""

    def test_period_inside_kagikakko_is_not_split(self):
        # 「」の中の句点では区切らず、1 文目は「「はい。」と彼は言った。」になる
        self.assertEqual(
            split_sentences("「はい。」と彼は言った。"),
            ["「はい。」と彼は言った。"],
        )

    def test_period_inside_double_kagikakko_is_not_split(self):
        # 『』の中の句点でも区切らない
        self.assertEqual(
            split_sentences("『本当。』と言った。次。"),
            ["『本当。』と言った。", "次。"],
        )

    def test_nested_brackets(self):
        # 入れ子の中の句点では区切らず、深さが 0 に戻ったところで区切る
        self.assertEqual(
            split_sentences("「彼は『そうだ。』と言った。」。次。"),
            ["「彼は『そうだ。』と言った。」。", "次。"],
        )

    def test_closing_bracket_after_separator_stays_in_sentence(self):
        # 区切りの記号の直後の閉じ括弧は、直前の文に含める
        self.assertEqual(
            split_sentences("「はい」。」と彼は言った。"),
            ["「はい」。」", "と彼は言った。"],
        )

    def test_unclosed_bracket_is_one_sentence_to_end(self):
        # 閉じていない括弧は、末尾まで 1 文として扱う
        self.assertEqual(
            split_sentences("「はい。いいえ。"),
            ["「はい。いいえ。"],
        )


class TestSplitWhitespace(unittest.TestCase):
    """空白の扱いを確かめるテスト。"""

    def test_strip_each_sentence(self):
        # 各文の前後の空白は取り除く
        self.assertEqual(
            split_sentences("  今日は晴れです。  明日は雨です。  "),
            ["今日は晴れです。", "明日は雨です。"],
        )

    def test_empty_string_returns_empty_list(self):
        # 空文字は空のリストを返す
        self.assertEqual(split_sentences(""), [])

    def test_whitespace_only_returns_empty_list(self):
        # 空白だけの入力は空のリストを返す
        self.assertEqual(split_sentences("   \n\t  "), [])

    def test_no_whitespace_only_sentence(self):
        # 区切りの後に空白だけが続いても、空白だけの文は作らない
        self.assertEqual(split_sentences("はい。 　 "), ["はい。"])


class TestSplitTypeError(unittest.TestCase):
    """型が違う入力で TypeError になることを確かめるテスト。"""

    def test_non_str_raises_type_error(self):
        # str 以外の入力は TypeError になる
        for value in (None, 1, 1.5, ["はい。"], b"bytes"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    split_sentences(value)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_alias_is_same_function(self):
        # 文分割は split_sentences と同じ関数オブジェクトを指す
        self.assertIs(日本語.文分割, split_sentences)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.文分割("今日は晴れです。明日は雨です。"), ["今日は晴れです。", "明日は雨です。"])


if __name__ == "__main__":
    unittest.main()
