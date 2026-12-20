"""jp_slug の単体テスト（unittest）。

期待値は、設計書の規則（NFKC・小文字化・区切りのハイフン化・80 文字以下）から手計算した値だけを書く。
"""

import unittest

from jp_slug import is_slug, to_slug
import 日本語


class TestToSlug(unittest.TestCase):
    """タイトルをスラッグにする to_slug のテスト。"""

    def test_hello_world(self):
        # 空白は 1 つのハイフンになり、英字は小文字になる
        self.assertEqual(to_slug("Hello World"), "hello-world")

    def test_fullwidth_alnum_becomes_halfwidth(self):
        # NFKC で全角の英数字が半角になり、英字は小文字になる
        self.assertEqual(to_slug("ＡＢＣ１２３"), "abc123")

    def test_consecutive_spaces_and_symbols_become_one_hyphen(self):
        # 連続する空白と記号は、それぞれ 1 つのハイフンにまとめる
        self.assertEqual(to_slug("a   b!!! c---d"), "a-b-c-d")

    def test_leading_and_trailing_separators_are_removed(self):
        # 先頭と末尾の空白・記号は取り除かれる
        self.assertEqual(to_slug("  --Hello--  "), "hello")

    def test_kanji_and_kana_are_removed(self):
        # 漢字・かなは読みに変換せず取り除く
        self.assertEqual(to_slug("Pythonでデータ分析"), "python")

    def test_kanji_only_raises_value_error(self):
        # 漢字だけでは英数字が残らないので ValueError
        with self.assertRaises(ValueError):
            to_slug("日本語")

    def test_empty_and_symbol_only_raise_value_error(self):
        # 空文字列や記号だけも英数字が残らないので ValueError
        with self.assertRaises(ValueError):
            to_slug("")
        with self.assertRaises(ValueError):
            to_slug("!!! ---")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError（bytes と None と int を確かめる）
        for value in (b"hello", None, 123):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    to_slug(value)


class TestIsSlug(unittest.TestCase):
    """スラッグの形を判定する is_slug のテスト。"""

    def test_valid_slugs_are_true(self):
        # 英小文字・数字・単独のハイフン区切りは True
        self.assertTrue(is_slug("hello-world"))
        self.assertTrue(is_slug("abc123"))
        self.assertTrue(is_slug("a-1-b"))

    def test_uppercase_is_false(self):
        # 大文字を含むと False
        self.assertFalse(is_slug("Hello"))
        self.assertFalse(is_slug("hello-World"))

    def test_leading_hyphen_is_false(self):
        # 先頭のハイフンは False
        self.assertFalse(is_slug("-abc"))

    def test_trailing_hyphen_is_false(self):
        # 末尾のハイフンは False
        self.assertFalse(is_slug("abc-"))

    def test_consecutive_hyphens_are_false(self):
        # 連続するハイフンは False
        self.assertFalse(is_slug("a--b"))

    def test_trailing_newline_is_false(self):
        # 末尾の改行を許さない（$ ではなく全体の照合にする）
        self.assertFalse(is_slug("abc\n"))

    def test_empty_is_false(self):
        # 空文字列は False
        self.assertFalse(is_slug(""))

    def test_length_80_is_true(self):
        # 80 文字ちょうどは True（ハイフン込み）
        self.assertTrue(is_slug("a" * 40 + "-" + "a" * 39))
        self.assertTrue(is_slug("a" * 80))

    def test_length_81_is_false(self):
        # 81 文字以上は False
        self.assertFalse(is_slug("a" * 81))
        self.assertFalse(is_slug("a" * 40 + "-" + "a" * 40))

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError（bytes と None と int を確かめる）
        for value in (b"hello", None, 123):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    is_slug(value)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（スラッグ化・スラッグ検査）のテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.スラッグ化, to_slug)
        self.assertIs(日本語.スラッグ検査, is_slug)

    def test_alias_behaves_like_original(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.スラッグ化("Hello World"), "hello-world")
        self.assertTrue(日本語.スラッグ検査("hello-world"))


if __name__ == "__main__":
    unittest.main()
