"""jp_mojibake の単体テスト（unittest）。

誤読の文字列は、テスト内で UTF-8 の日本語を cp932 や latin-1 で読んで作る。
既存ツールのテストデータは使わない。
"""

import math
import unittest

from jp_mojibake import looks_mojibake, mojibake_score, repair_mojibake
import 日本語


def _garble_cp932(text: str) -> str:
    """UTF-8 の文字列を cp932 で読んだ誤読の文字列を作る（テスト用の補助）。"""
    return text.encode("utf-8").decode("cp932")


class TestMojibakeScore(unittest.TestCase):
    """文字化け度（mojibake_score）の数え方を確かめるテスト。"""

    def test_empty_string_is_zero(self):
        # 空文字は 0.0 を返す
        self.assertEqual(mojibake_score(""), 0.0)

    def test_spaces_only_is_zero(self):
        # 空白だけの文字列も 0.0 を返す
        self.assertEqual(mojibake_score(" \t\u3000"), 0.0)

    def test_correct_japanese_is_zero(self):
        # 正しい日本語には疑わしい文字が無いので 0.0
        self.assertEqual(mojibake_score("今日はいい天気ですね"), 0.0)

    def test_ratio_excludes_spaces(self):
        # 「縺あ」は疑わしい 1 文字・全 2 文字で 0.5
        self.assertAlmostEqual(mojibake_score("縺あ"), 0.5)
        # 空白を挟んでも空白は数えないので同じ 0.5
        self.assertAlmostEqual(mojibake_score("縺 あ"), 0.5)

    def test_garbled_japanese_ratio(self):
        # 「こんにちは」を cp932 で誤読した文字列の割合を、手で数えた値と比べる
        garbled = _garble_cp932("こんにちは")
        # 誤読の文字列は 9 文字で、そのうち 縺 が 4 文字
        self.assertEqual(len(garbled), 9)
        self.assertAlmostEqual(mojibake_score(garbled), 4 / 9)

    def test_all_suspicious_is_one(self):
        # 疑わしい文字だけの文字列は 1.0
        self.assertAlmostEqual(mojibake_score("縺繧繝"), 1.0)

    def test_type_error_for_non_str(self):
        # str 以外（bytes・None）は TypeError
        with self.assertRaises(TypeError):
            mojibake_score(b"abc")
        with self.assertRaises(TypeError):
            mojibake_score(None)


class TestLooksMojibake(unittest.TestCase):
    """文字化け判定（looks_mojibake）の判定を確かめるテスト。"""

    def test_correct_japanese_is_false(self):
        # 正しい日本語は False
        self.assertFalse(looks_mojibake("こんにちは"))
        self.assertFalse(looks_mojibake("今日はいい天気ですね"))

    def test_ascii_is_false(self):
        # ASCII だけの文字列は False
        self.assertFalse(looks_mojibake("hello world"))

    def test_empty_is_false_with_default_threshold(self):
        # 空文字は文字化け度 0.0 で、既定の閾値 0.2 未満なので False
        self.assertFalse(looks_mojibake(""))

    def test_utf8_read_as_cp932_is_true(self):
        # UTF-8 の日本語を cp932 で誤読した文字列は True
        self.assertTrue(looks_mojibake(_garble_cp932("こんにちは")))
        self.assertTrue(looks_mojibake(_garble_cp932("メールを送りました")))

    def test_latin1_misread_is_true(self):
        # 「é」を UTF-8 で書いて latin-1 で読んだ「Ã©」は、疑わしい文字 Ã を含む
        # 「Ã©」は 2 文字のうち Ã の 1 文字なので 0.5。閾値 0.2 以上なので True
        self.assertTrue(looks_mojibake("é".encode("utf-8").decode("latin-1")))

    def test_threshold_boundary_is_inclusive(self):
        # 文字化け度が閾値と同じなら True（以上）
        self.assertTrue(looks_mojibake("縺あ", threshold=0.5))
        # 閾値が文字化け度より大きければ False
        self.assertFalse(looks_mojibake("縺あ", threshold=0.6))

    def test_threshold_range_edges_are_accepted(self):
        # 閾値 0.0 と 1.0 は範囲内なので例外にならない
        self.assertTrue(looks_mojibake("縺あ", threshold=0.0))
        self.assertFalse(looks_mojibake("縺あ", threshold=1.0))

    def test_threshold_out_of_range_is_value_error(self):
        # 0.0 から 1.0 の範囲外は ValueError
        with self.assertRaises(ValueError):
            looks_mojibake("縺あ", threshold=-0.1)
        with self.assertRaises(ValueError):
            looks_mojibake("縺あ", threshold=1.1)
        # NaN も範囲外として ValueError
        with self.assertRaises(ValueError):
            looks_mojibake("縺あ", threshold=math.nan)

    def test_threshold_non_number_is_type_error(self):
        # 数値でない閾値は TypeError（bool も含む）
        with self.assertRaises(TypeError):
            looks_mojibake("縺あ", threshold="0.2")
        with self.assertRaises(TypeError):
            looks_mojibake("縺あ", threshold=True)

    def test_text_non_str_is_type_error(self):
        # text が str でなければ TypeError
        with self.assertRaises(TypeError):
            looks_mojibake(b"abc")


class TestRepairMojibake(unittest.TestCase):
    """文字化け修復（repair_mojibake）の修復を確かめるテスト。"""

    def test_repairs_cp932_misread(self):
        # 誤読を元の日本語に戻す。元の文字列はテスト内で作る
        original = "こんにちは"
        garbled = _garble_cp932(original)
        self.assertEqual(repair_mojibake(garbled), original)

    def test_repairs_longer_text(self):
        # 長めの文字列も戻る
        original = "メールを送りました"
        garbled = _garble_cp932(original)
        self.assertEqual(repair_mojibake(garbled), original)

    def test_unrepairable_returns_original(self):
        # 修復できない文字列（cp932 で表せない文字を含む）は元のまま返る
        garbled = "é".encode("utf-8").decode("latin-1")
        self.assertEqual(repair_mojibake(garbled), garbled)

    def test_non_utf8_after_cp932_returns_original(self):
        # cp932 で符号化できても UTF-8 として読めない文字列は元のまま返る
        text = "日本語"
        self.assertEqual(repair_mojibake(text), text)

    def test_ascii_is_unchanged(self):
        # ASCII は符号化・復号ともに同じなので変わらない
        self.assertEqual(repair_mojibake("abc"), "abc")

    def test_empty_is_empty(self):
        # 空文字は空文字のまま
        self.assertEqual(repair_mojibake(""), "")

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            repair_mojibake(b"abc")


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクト
        self.assertIs(日本語.文字化け度, mojibake_score)
        self.assertIs(日本語.文字化け判定, looks_mojibake)
        self.assertIs(日本語.文字化け修復, repair_mojibake)


if __name__ == "__main__":
    unittest.main()
