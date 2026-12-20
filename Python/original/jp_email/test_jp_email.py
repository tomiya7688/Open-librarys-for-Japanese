"""jp_email の単体テスト（unittest）。

設計書（docs/libraries/jp-email.md）のテスト方針の全項目を確かめる。
実在の確認はしないため、形式だけの期待値を書く。
"""

import unittest

from jp_email import is_valid_email, normalize_email
import 日本語


class TestIsValidEmailBasic(unittest.TestCase):
    """基本の形式（is_valid_email）を確かめるテスト。"""

    def test_basic_valid(self):
        # user@example.com は正しい
        self.assertTrue(is_valid_email("user@example.com"))
        # 記号や複数のラベルを含む形式も正しい
        self.assertTrue(is_valid_email("a.b_c+d-e@sub.example.co.jp"))

    def test_missing_at_is_invalid(self):
        # @ のないものは不正
        self.assertFalse(is_valid_email("userexample.com"))
        self.assertFalse(is_valid_email(""))

    def test_multiple_at_is_invalid(self):
        # @ が 2 つ以上あるものは不正
        self.assertFalse(is_valid_email("a@b@example.com"))
        self.assertFalse(is_valid_email("a@@example.com"))
        self.assertFalse(is_valid_email("user@example.com@"))

    def test_local_allowed_symbols(self):
        # ローカル部で使ってよい記号（_ - +）と . の組み合わせは正しい
        self.assertTrue(is_valid_email("_-+.x@example.com"))
        self.assertTrue(is_valid_email("a-b+c_d@example.com"))


class TestLocalPartDots(unittest.TestCase):
    """ローカル部の . の位置（先頭・末尾・連続）を確かめるテスト。"""

    def test_leading_dot_is_invalid(self):
        # 先頭の . は不正
        self.assertFalse(is_valid_email(".user@example.com"))

    def test_trailing_dot_is_invalid(self):
        # 末尾の . は不正
        self.assertFalse(is_valid_email("user.@example.com"))

    def test_consecutive_dots_are_invalid(self):
        # 連続する .. は不正
        self.assertFalse(is_valid_email("us..er@example.com"))


class TestFullWidth(unittest.TestCase):
    """全角の文字や記号を含むものが不正になることを確かめるテスト。"""

    def test_fullwidth_at_is_invalid(self):
        # 全角の ＠ を含むものは不正
        self.assertFalse(is_valid_email("user＠example.com"))

    def test_fullwidth_letters_are_invalid(self):
        # 全角の英字を含むローカル部は不正
        self.assertFalse(is_valid_email("ｕｓｅｒ@example.com"))

    def test_fullwidth_dot_in_domain_is_invalid(self):
        # 全角のドットを含むドメイン部は不正
        self.assertFalse(is_valid_email("user@example．com"))


class TestWhitespace(unittest.TestCase):
    """空白（半角・全角・改行を含む）を含むものが不正になることを確かめるテスト。"""

    def test_inner_space_is_invalid(self):
        # 途中の半角空白は不正
        self.assertFalse(is_valid_email("user @example.com"))
        self.assertFalse(is_valid_email("user@ example.com"))

    def test_outer_space_is_invalid(self):
        # 前後の空白は is_valid_email では除かないため不正
        self.assertFalse(is_valid_email(" user@example.com"))
        self.assertFalse(is_valid_email("user@example.com "))

    def test_tab_and_newline_are_invalid(self):
        # タブや改行を含むものは不正（末尾の改行も許さない）
        self.assertFalse(is_valid_email("user\t@example.com"))
        self.assertFalse(is_valid_email("user@example.com\n"))

    def test_fullwidth_space_is_invalid(self):
        # 全角空白（U+3000）を含むものは不正
        self.assertFalse(is_valid_email("user\u3000@example.com"))
        self.assertFalse(is_valid_email("user@example.com\u3000"))


class TestDomainLabels(unittest.TestCase):
    """ドメイン部のラベルと最後のラベルの規則を確かめるテスト。"""

    def test_label_hyphen_position(self):
        # ラベルの先頭・末尾の - は不正。途中の - は正しい
        self.assertFalse(is_valid_email("user@-example.com"))
        self.assertFalse(is_valid_email("user@example-.com"))
        self.assertTrue(is_valid_email("user@example-1.com"))

    def test_label_invalid_characters(self):
        # ラベルに _ を含むものは不正
        self.assertFalse(is_valid_email("user@exa_mple.com"))

    def test_empty_label_is_invalid(self):
        # 連続するドットや先頭・末尾のドットによる空のラベルは不正
        self.assertFalse(is_valid_email("user@example..com"))
        self.assertFalse(is_valid_email("user@.example.com"))
        self.assertFalse(is_valid_email("user@example.com."))

    def test_domain_without_dot_is_invalid(self):
        # ドットのないドメイン（ラベルが 1 つ）は不正
        self.assertFalse(is_valid_email("user@localhost"))

    def test_last_label_must_be_two_or_more_letters(self):
        # 最後のラベルは 2 文字以上の英字だけ
        self.assertFalse(is_valid_email("user@example.c"))
        self.assertFalse(is_valid_email("user@example.c0m"))
        self.assertFalse(is_valid_email("user@example.1"))
        self.assertTrue(is_valid_email("user@example.co"))
        self.assertTrue(is_valid_email("user@example.museum"))


class TestNormalizeEmail(unittest.TestCase):
    """整形（normalize_email）がドメイン部だけを小文字にすることを確かめるテスト。"""

    def test_only_domain_is_lowercased(self):
        # ドメイン部だけ小文字になり、ローカル部は変わらない
        self.assertEqual(normalize_email("User.Name@Example.COM"), "User.Name@example.com")
        self.assertEqual(normalize_email("ABC@EXAMPLE.co.JP"), "ABC@example.co.jp")

    def test_strip_surrounding_spaces(self):
        # 前後の半角空白・タブ・改行は除かれる
        self.assertEqual(normalize_email("  user@example.com \t\n"), "user@example.com")

    def test_strip_surrounding_fullwidth_space(self):
        # 前後の全角空白は、前後の空白として除かれる
        self.assertEqual(normalize_email("\u3000user@example.com\u3000"), "user@example.com")

    def test_inner_space_raises_value_error(self):
        # 途中の空白は整形できないため ValueError
        with self.assertRaises(ValueError):
            normalize_email("user name@example.com")

    def test_invalid_form_raises_value_error(self):
        # 形式が不正なものは ValueError
        for text in ("userexample.com", "user..x@example.com", "ｕｓｅｒ@example.com", ""):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    normalize_email(text)

    def test_result_is_valid(self):
        # 整形の結果は、形式の検査でも正しいと判定される
        result = normalize_email(" Tomiya.Test@EXAMPLE.Com ")
        self.assertEqual(result, "Tomiya.Test@example.com")
        self.assertTrue(is_valid_email(result))


class TestTypeError(unittest.TestCase):
    """str 以外の入力が TypeError になることを確かめるテスト。"""

    NON_STR_VALUES = (None, 123, b"user@example.com", ["user@example.com"], True)

    def test_is_valid_email_type_error(self):
        # str 以外は TypeError
        for value in self.NON_STR_VALUES:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    is_valid_email(value)

    def test_normalize_email_type_error(self):
        # str 以外は TypeError（ValueError ではない）
        for value in self.NON_STR_VALUES:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    normalize_email(value)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.メール検査, is_valid_email)
        self.assertIs(日本語.メール整形, normalize_email)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ
        self.assertTrue(日本語.メール検査("user@example.com"))
        self.assertFalse(日本語.メール検査("user＠example.com"))
        self.assertEqual(日本語.メール整形(" User@EXAMPLE.com "), "User@example.com")


if __name__ == "__main__":
    unittest.main()
