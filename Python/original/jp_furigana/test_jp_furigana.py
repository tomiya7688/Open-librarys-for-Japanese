"""jp_furigana の単体テスト（unittest）。

期待値は、設計書の規則（ひらがな・カタカナの 0x60 のずれ、対象の文字の範囲）から手計算した値だけを書く。
"""

import unittest

from jp_furigana import is_katakana_reading, to_hiragana, to_katakana
import 日本語


class TestIsKatakanaReading(unittest.TestCase):
    """フリガナの検査（is_katakana_reading）を確かめるテスト。"""

    def test_katakana_with_space_is_true(self):
        # 半角空白を含むカタカナは True
        self.assertTrue(is_katakana_reading("ヤマダ タロウ"))
        self.assertTrue(is_katakana_reading("ワタナベ ユキ"))

    def test_full_width_space_is_true(self):
        # 全角空白（U+3000）を含むカタカナは True
        self.assertTrue(is_katakana_reading("ヤマダ\u3000タロウ"))

    def test_prolonged_sound_and_middle_dot_are_true(self):
        # 長音符（ー）と中黒（・）はフリガナとして使える
        self.assertTrue(is_katakana_reading("ラーメン"))
        self.assertTrue(is_katakana_reading("カ・ナ"))

    def test_voiced_v_is_true(self):
        # ヴ（U+30F4）はカタカナの範囲に入る
        self.assertTrue(is_katakana_reading("ヴァイオリン"))

    def test_hiragana_is_false(self):
        # ひらがなは False
        self.assertFalse(is_katakana_reading("やまだ"))

    def test_digit_is_false(self):
        # 数字が混ざると False
        self.assertFalse(is_katakana_reading("ヤマダ1"))

    def test_kanji_is_false(self):
        # 漢字は False
        self.assertFalse(is_katakana_reading("山田"))

    def test_empty_and_space_only_are_false(self):
        # 空文字・空白だけは False（空白を除いた結果が空になる）
        self.assertFalse(is_katakana_reading(""))
        self.assertFalse(is_katakana_reading(" "))
        self.assertFalse(is_katakana_reading(" \u3000 "))

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            is_katakana_reading(1)
        with self.assertRaises(TypeError):
            is_katakana_reading(None)


class TestToKatakana(unittest.TestCase):
    """ひらがなのカタカナ化（to_katakana）を確かめるテスト。"""

    def test_hiragana_to_katakana(self):
        # 「やまだ」は「ヤマダ」になる
        self.assertEqual(to_katakana("やまだ"), "ヤマダ")

    def test_prolonged_sound_mark_remains(self):
        # 長音符は変換せず残る
        self.assertEqual(to_katakana("ぎゅーにゅー"), "ギューニュー")

    def test_middle_dot_and_space_remain(self):
        # 中黒と空白はそのまま残る
        self.assertEqual(to_katakana("やまだ・たろう"), "ヤマダ・タロウ")
        self.assertEqual(to_katakana("やま だ"), "ヤマ ダ")

    def test_katakana_is_kept(self):
        # カタカナは変わらない
        self.assertEqual(to_katakana("ヤマダ"), "ヤマダ")

    def test_voiced_v_hiragana_to_katakana(self):
        # ゔ（U+3094）は ヴ（U+30F4）になる
        self.assertEqual(to_katakana("ゔ"), "ヴ")

    def test_empty_string(self):
        # 空文字は空文字
        self.assertEqual(to_katakana(""), "")

    def test_other_characters_raise_value_error(self):
        # 漢字・英数字・記号は ValueError
        with self.assertRaises(ValueError):
            to_katakana("山田")
        with self.assertRaises(ValueError):
            to_katakana("ヤマダ1")
        with self.assertRaises(ValueError):
            to_katakana("abc")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            to_katakana(None)


class TestToHiragana(unittest.TestCase):
    """カタカナのひらがな化（to_hiragana）を確かめるテスト。"""

    def test_katakana_to_hiragana(self):
        # 「ヤマダ」は「やまだ」になる
        self.assertEqual(to_hiragana("ヤマダ"), "やまだ")

    def test_prolonged_sound_mark_remains(self):
        # 長音符は変換せず残る（ラーメン → らーめん）
        self.assertEqual(to_hiragana("ラーメン"), "らーめん")

    def test_middle_dot_and_space_remain(self):
        # 中黒と全角空白はそのまま残る
        self.assertEqual(to_hiragana("ヤマダ・タロウ"), "やまだ・たろう")
        self.assertEqual(to_hiragana("ヤマダ\u3000タロウ"), "やまだ\u3000たろう")

    def test_voiced_v_katakana_to_hiragana(self):
        # ヴ（U+30F4）は ゔ（U+3094）になる
        self.assertEqual(to_hiragana("ヴ"), "ゔ")

    def test_empty_string(self):
        # 空文字は空文字
        self.assertEqual(to_hiragana(""), "")

    def test_round_trip(self):
        # カタカナ → ひらがな → カタカナで元に戻る
        self.assertEqual(to_katakana(to_hiragana("ヤマダ タロウ")), "ヤマダ タロウ")
        # ひらがな → カタカナ → ひらがなで元に戻る
        self.assertEqual(to_hiragana(to_katakana("やまだ たろう")), "やまだ たろう")

    def test_other_characters_raise_value_error(self):
        # 漢字・英数字・ひらがなは ValueError（ひらがな化の入力はカタカナだけ）
        with self.assertRaises(ValueError):
            to_hiragana("山田")
        with self.assertRaises(ValueError):
            to_hiragana("ヤマダ1")
        with self.assertRaises(ValueError):
            to_hiragana("やまだ")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            to_hiragana(b"abc")


class TestJapaneseAliases(unittest.TestCase):
    """日本語別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.フリガナ検査, is_katakana_reading)
        self.assertIs(日本語.カタカナ化, to_katakana)
        self.assertIs(日本語.ひらがな化, to_hiragana)


if __name__ == "__main__":
    unittest.main()
