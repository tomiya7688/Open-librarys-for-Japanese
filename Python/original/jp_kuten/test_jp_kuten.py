"""jp_kuten の単体テスト（unittest・標準ライブラリのみ）。

設計書 docs/libraries/jp-kuten.md のテスト方針を全部カバーする。
"""

import unittest

import jp_kuten
import 日本語


class TestKutenToChar(unittest.TestCase):
    """区点から文字への変換（kuten_to_char）を確かめる。"""

    def test_hiragana_a_from_kuten(self):
        # 区点 (4, 2) は「あ」になる
        self.assertEqual(jp_kuten.kuten_to_char(4, 2), "あ")

    def test_kanji_from_kuten(self):
        # 区点 (16, 1) は「亜」になる（漢字も区点を持つ）
        self.assertEqual(jp_kuten.kuten_to_char(16, 1), "亜")

    def test_ideographic_space(self):
        # 区点 (1, 1) は全角スペース U+3000 になる
        self.assertEqual(jp_kuten.kuten_to_char(1, 1), "\u3000")

    def test_out_of_range_raises_value_error(self):
        # 区・点が範囲外（0 や 95）なら ValueError
        for ku, ten in [(0, 1), (1, 0), (95, 1), (1, 95), (-1, 2), (4, 100)]:
            with self.subTest(ku=ku, ten=ten):
                with self.assertRaises(ValueError):
                    jp_kuten.kuten_to_char(ku, ten)

    def test_type_error_for_non_int(self):
        # 区・点が int 以外（str・float・None）なら TypeError
        for ku, ten in [("4", 2), (4, "2"), (4.0, 2), (4, 2.0), (None, 2), (4, None)]:
            with self.subTest(ku=ku, ten=ten):
                with self.assertRaises(TypeError):
                    jp_kuten.kuten_to_char(ku, ten)

    def test_bool_is_type_error(self):
        # bool は int として扱わず、TypeError になる
        with self.assertRaises(TypeError):
            jp_kuten.kuten_to_char(True, 2)
        with self.assertRaises(TypeError):
            jp_kuten.kuten_to_char(4, False)

    def test_unassigned_kuten_raises_value_error(self):
        # JIS X 0208 に割り当てのない区点は ValueError（例: 区点 (9, 1) は未割当）
        with self.assertRaises(ValueError):
            jp_kuten.kuten_to_char(9, 1)
        # 未割当の区点 (2, 15) も ValueError
        with self.assertRaises(ValueError):
            jp_kuten.kuten_to_char(2, 15)


class TestCharToKuten(unittest.TestCase):
    """文字から区点への変換（char_to_kuten）を確かめる。"""

    def test_hiragana_a_to_kuten(self):
        # 「あ」は区点 (4, 2) になる
        self.assertEqual(jp_kuten.char_to_kuten("あ"), (4, 2))

    def test_kanji_has_kuten(self):
        # 漢字「漢」は区点を持つ（16 区以降の第一・第二水準）
        ku, ten = jp_kuten.char_to_kuten("漢")
        self.assertTrue(1 <= ku <= 94)
        self.assertTrue(1 <= ten <= 94)
        self.assertEqual(jp_kuten.kuten_to_char(ku, ten), "漢")

    def test_returns_tuple_of_ints(self):
        # 戻り値は (区, 点) の tuple で、要素は int
        result = jp_kuten.char_to_kuten("あ")
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertTrue(all(isinstance(v, int) for v in result))

    def test_emoji_raises_value_error(self):
        # 絵文字は JIS X 0208 に無いので ValueError
        with self.assertRaises(ValueError):
            jp_kuten.char_to_kuten("\U0001F600")

    def test_halfwidth_katakana_raises_value_error(self):
        # 半角カナは JIS X 0208 に無いので ValueError
        with self.assertRaises(ValueError):
            jp_kuten.char_to_kuten("\uff71")

    def test_ascii_and_yen_raise_value_error(self):
        # ASCII や JIS X 0201 のローマ字（¥）は JIS X 0208 の文字ではないので ValueError
        for ch in ["a", "~", "\u00a5"]:
            with self.subTest(ch=ch):
                with self.assertRaises(ValueError):
                    jp_kuten.char_to_kuten(ch)

    def test_empty_and_multi_char_raise_value_error(self):
        # 空文字と 2 文字以上は ValueError
        for ch in ["", "あい"]:
            with self.subTest(ch=ch):
                with self.assertRaises(ValueError):
                    jp_kuten.char_to_kuten(ch)

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        for value in [4, None, b"a"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jp_kuten.char_to_kuten(value)


class TestRoundTrip(unittest.TestCase):
    """区点と文字の往復変換を全件で確かめる。"""

    def test_roundtrip_all_valid_kuten(self):
        # 全 94×94 の区点を一周し、有効な区点は文字を経て同じ区点に戻る
        valid_count = 0
        for ku in range(1, 95):
            for ten in range(1, 95):
                try:
                    ch = jp_kuten.kuten_to_char(ku, ten)
                except ValueError:
                    # 無効な区点（未割当）は往復の対象から除く
                    continue
                valid_count += 1
                with self.subTest(ku=ku, ten=ten):
                    self.assertEqual(jp_kuten.char_to_kuten(ch), (ku, ten))
        # JIS X 0208 の文字数（6879）と一致することを確かめる
        self.assertEqual(valid_count, 6879)


class TestIsJisX0208(unittest.TestCase):
    """JIS X 0208 判定（is_jis_x0208）を確かめる。"""

    def test_hiragana_and_kanji_are_true(self):
        # 「あ」と「漢」は JIS X 0208 の範囲にある
        self.assertIs(jp_kuten.is_jis_x0208("あ"), True)
        self.assertIs(jp_kuten.is_jis_x0208("漢"), True)

    def test_emoji_and_halfwidth_are_false(self):
        # 絵文字と半角カナは JIS X 0208 の範囲にない
        self.assertIs(jp_kuten.is_jis_x0208("\U0001F600"), False)
        self.assertIs(jp_kuten.is_jis_x0208("\uff71"), False)

    def test_ascii_is_false(self):
        # ASCII は JIS X 0208 の範囲にない
        self.assertIs(jp_kuten.is_jis_x0208("a"), False)

    def test_invalid_input_raises(self):
        # 空文字・2 文字以上は ValueError、str 以外は TypeError
        with self.assertRaises(ValueError):
            jp_kuten.is_jis_x0208("")
        with self.assertRaises(ValueError):
            jp_kuten.is_jis_x0208("あい")
        with self.assertRaises(TypeError):
            jp_kuten.is_jis_x0208(4)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名モジュール（日本語）が英語名と同じ関数を指すことを確かめる。"""

    def test_alias_objects_are_identical(self):
        # 日本語の別名は英語名と同じ関数オブジェクトである
        self.assertIs(日本語.区点から文字, jp_kuten.kuten_to_char)
        self.assertIs(日本語.文字から区点, jp_kuten.char_to_kuten)
        self.assertIs(日本語.JIS_X_0208_判定, jp_kuten.is_jis_x0208)

    def test_alias_works(self):
        # 日本語の名前でも同じ結果になる
        self.assertEqual(日本語.区点から文字(4, 2), "あ")
        self.assertEqual(日本語.文字から区点("あ"), (4, 2))


if __name__ == "__main__":
    unittest.main()
