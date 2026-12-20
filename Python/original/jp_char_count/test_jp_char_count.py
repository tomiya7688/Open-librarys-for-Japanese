"""jp_char_count の単体テスト（unittest）。

期待値は、設計書の規則と簡易表の範囲から手計算した値だけを書く。
"""

import unittest

from jp_char_count import count_characters, count_width
import 日本語


class TestCountCharacters(unittest.TestCase):
    """文字数（count_characters）の数え方を確かめるテスト。"""

    def test_default_excludes_spaces(self):
        # 「あいう abc」は、空白 1 つを除くと あ・い・う・a・b・c の 6 文字
        self.assertEqual(count_characters("あいう abc"), 6)

    def test_count_spaces_true_counts_spaces(self):
        # count_spaces=True なら空白を含めて 7 文字
        self.assertEqual(count_characters("あいう abc", count_spaces=True), 7)

    def test_half_space_and_tab(self):
        # 半角の空白・タブは、既定では数えず、True のときだけ数える
        self.assertEqual(count_characters(" "), 0)
        self.assertEqual(count_characters(" ", count_spaces=True), 1)
        self.assertEqual(count_characters("\t"), 0)
        self.assertEqual(count_characters("\t", count_spaces=True), 1)
        # 「a\tb」は既定で 2 文字、True で 3 文字
        self.assertEqual(count_characters("a\tb"), 2)
        self.assertEqual(count_characters("a\tb", count_spaces=True), 3)

    def test_full_width_space_u3000(self):
        # 全角の空白（U+3000）は、既定では数えず、True のときだけ数える
        self.assertEqual(count_characters("\u3000"), 0)
        self.assertEqual(count_characters("\u3000", count_spaces=True), 1)
        # 「あ　い」（全角の空白を挟む）は既定で 2 文字、True で 3 文字
        self.assertEqual(count_characters("あ\u3000い"), 2)
        self.assertEqual(count_characters("あ\u3000い", count_spaces=True), 3)

    def test_newlines_never_counted(self):
        # 改行は count_spaces に関係なく数えない
        self.assertEqual(count_characters("\r\n\r\n"), 0)
        self.assertEqual(count_characters("\r\n\r\n", count_spaces=True), 0)
        # 「a\r\nb\nc\rd」は改行を除いて 4 文字（どちらの設定でも同じ）
        self.assertEqual(count_characters("a\r\nb\nc\rd"), 4)
        self.assertEqual(count_characters("a\r\nb\nc\rd", count_spaces=True), 4)

    def test_counts_code_points(self):
        # 1 文字がコードポイント 1 つとして数えられる（U+20000 は補助面の文字）
        self.assertEqual(count_characters("\U00020000"), 1)
        # 補助面の文字 2 つは 2 文字
        self.assertEqual(count_characters("\U00020000\U00020001"), 2)

    def test_empty_string(self):
        # 空文字は 0
        self.assertEqual(count_characters(""), 0)


class TestCountWidth(unittest.TestCase):
    """幅別文字数（count_width）の全角・半角の振り分けを確かめるテスト。"""

    def test_mixed_text(self):
        # 「あいう abc」は全角 3（あいう）・半角 3（abc）。空白は数えない
        self.assertEqual(count_width("あいう abc"), (3, 3))

    def test_half_width_ascii(self):
        # 半角の英字は半角として数える
        self.assertEqual(count_width("ABC"), (0, 3))

    def test_full_width_latin(self):
        # 全角の英字（U+FF21 など）は全角として数える
        self.assertEqual(count_width("ＡＢＣ"), (3, 0))

    def test_half_width_katakana(self):
        # 半角のカタカナ（U+FF71 から）は簡易表の範囲外なので半角
        self.assertEqual(count_width("ｱｲｳ"), (0, 3))

    def test_kanji_and_hangul(self):
        # 漢字（U+6F22 U+5B57）は全角、ハングル（U+D55C U+AD6D）は全角
        self.assertEqual(count_width("漢字"), (2, 0))
        self.assertEqual(count_width("한국"), (2, 0))

    def test_u3000_is_full_width(self):
        # 全角の空白（U+3000）は全角として数える
        self.assertEqual(count_width("\u3000"), (1, 0))
        # 全角の空白と半角の英字は、全角 1・半角 1
        self.assertEqual(count_width("\u3000a"), (1, 1))

    def test_u303f_is_half_width(self):
        # U+303F は簡易表の範囲に入るが、半角として数える
        self.assertEqual(count_width("\u303f"), (0, 1))

    def test_range_boundaries(self):
        # 簡易表の各範囲の両端は全角、その外側は半角
        cases = [
            ("\u1100", (1, 0)),
            ("\u115f", (1, 0)),
            ("\u1160", (0, 1)),
            ("\u2e80", (1, 0)),
            ("\ua4cf", (1, 0)),
            ("\ua4d0", (0, 1)),
            ("\uac00", (1, 0)),
            ("\ud7a3", (1, 0)),
            ("\ud7a4", (0, 1)),
            ("\uf900", (1, 0)),
            ("\uf8ff", (0, 1)),
            ("\ufe30", (1, 0)),
            ("\ufe4f", (1, 0)),
            ("\ufe50", (0, 1)),
            ("\uff00", (1, 0)),
            ("\uff60", (1, 0)),
            ("\uff61", (0, 1)),
            ("\uffe0", (1, 0)),
            ("\uffe6", (1, 0)),
            ("\uffe7", (0, 1)),
            ("\U00020000", (1, 0)),
            ("\U0003fffd", (1, 0)),
            ("\U0003fffe", (0, 1)),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(count_width(text), expected)

    def test_newlines_and_spaces_not_counted(self):
        # 改行・半角の空白・タブは、全角にも半角にも数えない
        # 「あ\n い\r\n」は全角 2（あ・い）、半角 0
        self.assertEqual(count_width("あ\n い\r\n"), (2, 0))
        # 「a b\tc\r\n」は半角 3（a・b・c）
        self.assertEqual(count_width("a b\tc\r\n"), (0, 3))

    def test_empty_string(self):
        # 空文字は (0, 0)
        self.assertEqual(count_width(""), (0, 0))


class TestTypeError(unittest.TestCase):
    """str 以外の入力が TypeError になることを確かめるテスト。"""

    def test_count_characters_rejects_non_str(self):
        # None・bytes・数値は TypeError
        for value in (None, b"abc", 123, ["あ"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    count_characters(value)

    def test_count_width_rejects_non_str(self):
        # None・bytes・数値は TypeError
        for value in (None, b"abc", 123, ["あ"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    count_width(value)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.文字数, count_characters)
        self.assertIs(日本語.幅別文字数, count_width)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.文字数("あいう abc"), 6)
        self.assertEqual(日本語.幅別文字数("あいう abc"), (3, 3))


if __name__ == "__main__":
    unittest.main()
