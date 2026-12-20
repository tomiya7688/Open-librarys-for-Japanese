"""jp_counter の単体テスト（unittest）。

設計書（docs/libraries/jp-counter.md）のテスト方針の全項目を確かめる。
"""

import unittest

from jp_counter import counter_for, format_count

# 規則の表（名詞と助数詞が同じ字）
_TABLE_NOUNS = ["人", "本", "枚", "匹", "台", "冊", "個", "杯", "足", "軒"]


class CounterForTest(unittest.TestCase):
    """counter_for の確かめ。"""

    def test_book_returns_book_counter(self):
        # 設計書: counter_for("本") が「本」になる
        self.assertEqual(counter_for("本"), "本")

    def test_every_table_entry(self):
        # 表の 10 種類すべてで、名詞と同じ助数詞が返る
        for noun in _TABLE_NOUNS:
            with self.subTest(noun=noun):
                self.assertEqual(counter_for(noun), noun)

    def test_unknown_noun_raises_value_error(self):
        # 設計書: 表にない名詞は ValueError
        with self.assertRaises(ValueError):
            counter_for("犬")

    def test_empty_string_raises_value_error(self):
        # 空文字も表にない名詞なので ValueError
        with self.assertRaises(ValueError):
            counter_for("")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        for value in [1, None, ["本"], b"book"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    counter_for(value)


class FormatCountTest(unittest.TestCase):
    """format_count の確かめ。"""

    def test_three_books(self):
        # 設計書: format_count(3, "冊") が「3冊」になる
        self.assertEqual(format_count(3, "冊"), "3冊")

    def test_zero_is_allowed(self):
        # 0 は負ではないので「0人」になる
        self.assertEqual(format_count(0, "人"), "0人")

    def test_large_number_stays_half_width(self):
        # 大きい数も半角の数字のまま
        self.assertEqual(format_count(1234567, "枚"), "1234567枚")

    def test_every_table_entry(self):
        # 表の 10 種類すべてで、数の後ろに助数詞が続く
        for noun in _TABLE_NOUNS:
            with self.subTest(noun=noun):
                self.assertEqual(format_count(2, noun), "2" + noun)

    def test_negative_number_raises_value_error(self):
        # 設計書: 負の数は ValueError
        with self.assertRaises(ValueError):
            format_count(-1, "本")

    def test_unknown_noun_raises_value_error(self):
        # noun の検査は counter_for に任せるので、表にない名詞は ValueError
        with self.assertRaises(ValueError):
            format_count(3, "犬")

    def test_bool_number_raises_type_error(self):
        # 設計書: bool は TypeError（True も False も）
        for value in [True, False]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    format_count(value, "本")

    def test_str_number_raises_type_error(self):
        # 設計書: str の数は TypeError
        with self.assertRaises(TypeError):
            format_count("3", "冊")

    def test_float_number_raises_type_error(self):
        # int 以外（小数）も TypeError
        with self.assertRaises(TypeError):
            format_count(3.0, "冊")

    def test_non_str_noun_raises_type_error(self):
        # noun が str でなければ counter_for から TypeError が伝わる
        with self.assertRaises(TypeError):
            format_count(3, 3)


if __name__ == "__main__":
    unittest.main()
