"""jp_honorific の単体テスト（unittest）。

期待値は、設計書の規則（敬称は様・さん・先生・殿・君のみ、既定は「様」、姓名の入れ替えは 2 語のみ）から手で求めた値だけを書く。
"""

import unittest

from jp_honorific import add_honorific, reverse_name_order
import 日本語


class TestAddHonorific(unittest.TestCase):
    """敬称の付与（add_honorific）を確かめるテスト。"""

    def test_default_honorific_is_sama(self):
        # 敬称を省略すると「様」が付く
        self.assertEqual(add_honorific("山田"), "山田様")

    def test_each_allowed_honorific(self):
        # 受け付ける敬称は、それぞれ末尾に付く
        self.assertEqual(add_honorific("山田", "さん"), "山田さん")
        self.assertEqual(add_honorific("山田", "先生"), "山田先生")
        self.assertEqual(add_honorific("山田", "殿"), "山田殿")
        self.assertEqual(add_honorific("山田", "君"), "山田君")
        self.assertEqual(add_honorific("山田", "様"), "山田様")

    def test_disallowed_honorific_raises_value_error(self):
        # 一覧にない敬称は ValueError
        with self.assertRaises(ValueError):
            add_honorific("山田", "ちゃん")
        with self.assertRaises(ValueError):
            add_honorific("山田", "")
        with self.assertRaises(ValueError):
            add_honorific("山田", "さま")

    def test_no_duplicate_when_already_ends_with_same_honorific(self):
        # 既に「様」で終わる名前には重ねて付けず、そのまま返す
        self.assertEqual(add_honorific("山田様"), "山田様")
        # 「さん」「先生」「殿」「君」も同様
        self.assertEqual(add_honorific("山田さん", "さん"), "山田さん")
        self.assertEqual(add_honorific("山田先生", "先生"), "山田先生")
        self.assertEqual(add_honorific("山田殿", "殿"), "山田殿")
        self.assertEqual(add_honorific("山田君", "君"), "山田君")

    def test_different_honorific_is_still_appended(self):
        # 別の敬称で終わる名前には、指定の敬称を付ける
        self.assertEqual(add_honorific("山田様", "さん"), "山田様さん")

    def test_empty_or_blank_name_raises_value_error(self):
        # 空の氏名は ValueError
        with self.assertRaises(ValueError):
            add_honorific("")
        # 空白だけの氏名も ValueError（半角・全角のどちらも）
        with self.assertRaises(ValueError):
            add_honorific(" ")
        with self.assertRaises(ValueError):
            add_honorific("\u3000\u3000")

    def test_non_str_name_raises_type_error(self):
        # 氏名が str でなければ TypeError
        with self.assertRaises(TypeError):
            add_honorific(None)
        with self.assertRaises(TypeError):
            add_honorific(123)
        with self.assertRaises(TypeError):
            add_honorific(b"yamada")

    def test_non_str_honorific_raises_type_error(self):
        # 敬称が str でなければ TypeError
        with self.assertRaises(TypeError):
            add_honorific("山田", None)
        with self.assertRaises(TypeError):
            add_honorific("山田", 1)


class TestReverseNameOrder(unittest.TestCase):
    """姓名の入れ替え（reverse_name_order）を確かめるテスト。"""

    def test_half_width_space(self):
        # 半角の空白で区切られた 2 語は、順を入れ替える
        self.assertEqual(reverse_name_order("山田 太郎"), "太郎 山田")

    def test_full_width_space_gives_same_result(self):
        # 全角の空白でも同じ結果になる（区切りの空白は元の文字をそのまま使う）
        self.assertEqual(reverse_name_order("山田\u3000太郎"), "太郎\u3000山田")
        self.assertEqual(
            reverse_name_order("山田\u3000太郎").replace("\u3000", " "),
            reverse_name_order("山田 太郎"),
        )

    def test_no_separator_raises_value_error(self):
        # 区切りのない名前は ValueError
        with self.assertRaises(ValueError):
            reverse_name_order("山田太郎")

    def test_three_or_more_words_raise_value_error(self):
        # 3 語以上は ValueError（半角・全角の混在も含む）
        with self.assertRaises(ValueError):
            reverse_name_order("山田 太郎 次郎")
        with self.assertRaises(ValueError):
            reverse_name_order("山田\u3000太郎 次郎")

    def test_empty_or_blank_raises_value_error(self):
        # 空・空白だけは 2 語ではないので ValueError
        with self.assertRaises(ValueError):
            reverse_name_order("")
        with self.assertRaises(ValueError):
            reverse_name_order(" ")

    def test_extra_spaces_raise_value_error(self):
        # 連続した空白や前後の空白は 2 語の形にならないので ValueError
        with self.assertRaises(ValueError):
            reverse_name_order("山田  太郎")
        with self.assertRaises(ValueError):
            reverse_name_order(" 山田 太郎")
        with self.assertRaises(ValueError):
            reverse_name_order("山田 太郎 ")

    def test_non_str_raises_type_error(self):
        # str でなければ TypeError
        with self.assertRaises(TypeError):
            reverse_name_order(None)
        with self.assertRaises(TypeError):
            reverse_name_order(["山田", "太郎"])


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）を確かめるテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 別名は英語名と同じ関数オブジェクトである
        self.assertIs(日本語.敬称を付ける, add_honorific)
        self.assertIs(日本語.姓名を入れ替える, reverse_name_order)

    def test_alias_call_works(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.敬称を付ける("山田", "さん"), "山田さん")
        self.assertEqual(日本語.姓名を入れ替える("山田 太郎"), "太郎 山田")


if __name__ == "__main__":
    unittest.main()
