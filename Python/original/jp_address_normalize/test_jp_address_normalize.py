"""jp_address_normalize の単体テスト（unittest）。

期待値は、設計書の規則（全角の数字を半角、ハイフン類を - に統一、番地の分解）から手で決めた値だけを書く。
"""

import unittest

from jp_address_normalize import normalize_address, split_block_number
import 日本語

# 全角の数字と、それに対応する半角の数字
FULL_DIGITS = "０１２３４５６７８９"
HALF_DIGITS = "0123456789"

# 半角の - に統一されるべきハイフン類
HYPHEN_VARIANTS = ("－", "ー", "−", "―", "‐")


class TestNormalizeDigits(unittest.TestCase):
    """全角の数字が半角になることを確かめるテスト。"""

    def test_full_width_digits_become_half_width(self):
        # ０〜９ がそれぞれ 0〜9 になる
        self.assertEqual(normalize_address(FULL_DIGITS), HALF_DIGITS)

    def test_mixed_address_digits(self):
        # 住所の中の全角の数字だけが半角になり、漢字は残る
        self.assertEqual(normalize_address("東京都１２３番地"), "東京都123番地")

    def test_half_width_digits_unchanged(self):
        # 半角の数字はそのまま
        self.assertEqual(normalize_address("1丁目2番3号"), "1丁目2番3号")


class TestNormalizeHyphens(unittest.TestCase):
    """ハイフン類が半角の - に統一されることを確かめるテスト。"""

    def test_each_hyphen_variant_becomes_hyphen(self):
        # それぞれのハイフン類は半角の - になる
        for hyphen in HYPHEN_VARIANTS:
            with self.subTest(hyphen=hyphen):
                self.assertEqual(normalize_address("1" + hyphen + "2"), "1-2")

    def test_mixed_hyphens_and_digits(self):
        # 全角の数字とハイフン類が同時に統一される
        self.assertEqual(normalize_address("１－２ー３−４―５‐６"), "1-2-3-4-5-6")

    def test_ascii_hyphen_unchanged(self):
        # 半角の - はそのまま
        self.assertEqual(normalize_address("1-2"), "1-2")


class TestNormalizeKeepsWords(unittest.TestCase):
    """丁目・番地・番・号の語がそのまま残ることを確かめるテスト。"""

    def test_block_words_are_kept(self):
        # 丁目・番地・番・号は変換されない
        self.assertEqual(normalize_address("１丁目２番地３番４号"), "1丁目2番地3番4号")


class TestSplitBlockNumber(unittest.TestCase):
    """末尾の番地部分を（丁目・番地・号）に分けるテスト。"""

    def test_full_form_is_split(self):
        # 「1丁目2番3号」は 1・2・3 に分かれる
        self.assertEqual(split_block_number("1丁目2番3号"), ("1", "2", "3"))

    def test_banchi_word_form(self):
        # 「番地」の語を付けた形も番地として読む
        self.assertEqual(split_block_number("1丁目2番地3号"), ("1", "2", "3"))

    def test_without_chome_and_go_gives_none(self):
        # 丁目・号が無い場合は None
        self.assertEqual(split_block_number("2番"), (None, "2", None))
        self.assertEqual(split_block_number("2番地"), (None, "2", None))

    def test_without_go_gives_none(self):
        # 号が無い場合は号だけ None
        self.assertEqual(split_block_number("1丁目2番"), ("1", "2", None))

    def test_without_chome_gives_none(self):
        # 丁目が無い場合は丁目だけ None
        self.assertEqual(split_block_number("2番3号"), (None, "2", "3"))

    def test_address_prefix_is_ignored(self):
        # 末尾の番地部分だけを分ける
        self.assertEqual(split_block_number("東京都千代田区1丁目2番3号"), ("1", "2", "3"))

    def test_full_width_input_is_accepted(self):
        # 全角の数字の入力も正規化してから分ける
        self.assertEqual(split_block_number("１丁目２番３号"), ("1", "2", "3"))

    def test_normalized_input_is_accepted(self):
        # normalize_address を通した形も分けられる
        normalized = normalize_address("東京都１丁目２番３号")
        self.assertEqual(split_block_number(normalized), ("1", "2", "3"))

    def test_hyphen_form_is_split(self):
        # 半角ハイフン形（丁目-番地-号）も分けられる
        self.assertEqual(split_block_number("1-2-3"), ("1", "2", "3"))
        self.assertEqual(split_block_number("１－２ー３"), ("1", "2", "3"))

    def test_unreadable_block_is_value_error(self):
        # 番地が読み取れない文字列は ValueError
        for text in ("", "東京都", "番地", "丁目番地号", "abc", "1丁目3号", "12", "1-2"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    split_block_number(text)


class TestTypeError(unittest.TestCase):
    """str 以外の入力で TypeError になることを確かめるテスト。"""

    def test_normalize_rejects_non_str(self):
        # str 以外は TypeError
        for value in (None, 1, 1.5, b"1-2", ["1"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    normalize_address(value)

    def test_split_rejects_non_str(self):
        # str 以外は TypeError
        for value in (None, 1, 1.5, b"1-2", ["1"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    split_block_number(value)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.住所整形, normalize_address)
        self.assertIs(日本語.番地分解, split_block_number)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.住所整形("１丁目２番３号"), "1丁目2番3号")
        self.assertEqual(日本語.番地分解("1丁目2番3号"), ("1", "2", "3"))


if __name__ == "__main__":
    unittest.main()
