"""jp_ruby の単体テスト（unittest）。

期待値は、設計書の規則（<ruby>本文<rt>読み</rt></ruby> の形・エスケープ・読みが無い場合）から
手で書いた値だけを使う。
"""

import unittest

from jp_ruby import escape, ruby, ruby_text
import 日本語


class TestRuby(unittest.TestCase):
    """ruby（1 組の振り仮名）の変換を確かめるテスト。"""

    def test_basic_output(self):
        # 設計書の基本の形: <ruby>本文<rt>読み</rt></ruby>
        self.assertEqual(ruby("漢字", "かんじ"), "<ruby>漢字<rt>かんじ</rt></ruby>")

    def test_escapes_base_and_reading(self):
        # 本文の <script> が実体参照になり、タグとして出ないこと
        result = ruby("<script>", "x")
        self.assertEqual(result, "<ruby>&lt;script&gt;<rt>x</rt></ruby>")
        self.assertNotIn("<script>", result)
        # 読みに含まれる引用符もエスケープされること
        self.assertEqual(
            ruby("a", '"><img src=x onerror=alert(1)>'),
            "<ruby>a<rt>&quot;&gt;&lt;img src=x onerror=alert(1)&gt;</rt></ruby>",
        )

    def test_reading_none_gives_base_only(self):
        # 読みが None なら <ruby> を付けず、本文だけを出す
        self.assertEqual(ruby("漢字", None), "漢字")
        self.assertNotIn("<ruby>", ruby("漢字", None))

    def test_reading_empty_gives_base_only(self):
        # 読みが空文字列なら <ruby> を付けず、本文だけを出す
        self.assertEqual(ruby("漢字", ""), "漢字")
        self.assertNotIn("<ruby>", ruby("漢字", ""))

    def test_reading_omitted_gives_base_only(self):
        # 読みの引数を省略した場合も、本文だけを出す
        self.assertEqual(ruby("漢字"), "漢字")

    def test_base_without_reading_is_escaped(self):
        # 読みが無くても本文はエスケープされる
        self.assertEqual(ruby("<b>", None), "&lt;b&gt;")
        self.assertEqual(ruby("<b>", ""), "&lt;b&gt;")

    def test_empty_base_raises_value_error(self):
        # 本文が空文字列なら ValueError（読みの有無に関係なく）
        with self.assertRaises(ValueError):
            ruby("", "かんじ")
        with self.assertRaises(ValueError):
            ruby("", None)

    def test_base_type_error(self):
        # 本文が str でなければ TypeError
        with self.assertRaises(TypeError):
            ruby(None, "かんじ")
        with self.assertRaises(TypeError):
            ruby(123, "かんじ")
        with self.assertRaises(TypeError):
            ruby("漢字".encode("utf-8"), "かんじ")

    def test_reading_type_error(self):
        # 読みが str でなく、None でもなければ TypeError
        with self.assertRaises(TypeError):
            ruby("漢字", 123)
        with self.assertRaises(TypeError):
            ruby("漢字", ["かんじ"])


class TestRubyText(unittest.TestCase):
    """ruby_text（複数の組の連結）を確かめるテスト。"""

    def test_concatenates_pairs(self):
        # 複数の組を順に連結する
        self.assertEqual(
            ruby_text([("漢字", "かんじ"), ("仮名", "かな")]),
            "<ruby>漢字<rt>かんじ</rt></ruby><ruby>仮名<rt>かな</rt></ruby>",
        )

    def test_pair_without_reading_outputs_base_only(self):
        # 読みが無い組（None・空文字列）は本文だけを出す
        self.assertEqual(
            ruby_text([("漢字", "かんじ"), ("の", None), ("字", "")]),
            "<ruby>漢字<rt>かんじ</rt></ruby>の字",
        )

    def test_escapes_each_pair(self):
        # 各組の本文と読みがエスケープされる
        self.assertEqual(
            ruby_text([("<a>", "&")]),
            "<ruby>&lt;a&gt;<rt>&amp;</rt></ruby>",
        )

    def test_accepts_any_iterable(self):
        # リストでも、ジェネレータのような反復可能オブジェクトでも使える
        gen = (pair for pair in [("漢字", "かんじ")])
        self.assertEqual(ruby_text(gen), "<ruby>漢字<rt>かんじ</rt></ruby>")

    def test_empty_pairs_gives_empty_string(self):
        # 組が無ければ空文字列
        self.assertEqual(ruby_text([]), "")

    def test_pair_not_2_tuple_raises_value_error(self):
        # 2 要素の tuple でない組は ValueError
        with self.assertRaises(ValueError):
            ruby_text([["漢字", "かんじ"]])
        with self.assertRaises(ValueError):
            ruby_text([("漢字",)])
        with self.assertRaises(ValueError):
            ruby_text([("漢字", "かんじ", "x")])
        with self.assertRaises(ValueError):
            ruby_text(["漢字"])

    def test_empty_base_in_pair_raises_value_error(self):
        # 組の本文が空なら ValueError
        with self.assertRaises(ValueError):
            ruby_text([("", "かんじ")])

    def test_type_error_in_pair(self):
        # 組の本文・読みの型が不正なら TypeError
        with self.assertRaises(TypeError):
            ruby_text([(None, "かんじ")])
        with self.assertRaises(TypeError):
            ruby_text([("漢字", 1)])

    def test_non_iterable_raises_type_error(self):
        # pairs が反復可能でなければ TypeError
        with self.assertRaises(TypeError):
            ruby_text(None)


class TestEscape(unittest.TestCase):
    """escape（HTML の特殊文字のエスケープ）を確かめるテスト。"""

    def test_escapes_five_characters(self):
        # & < > " ' の 5 文字がすべて実体参照になる
        self.assertEqual(escape("&<>\"'"), "&amp;&lt;&gt;&quot;&#x27;")

    def test_plain_text_unchanged(self):
        # 特殊文字が無ければそのまま
        self.assertEqual(escape("漢字かな"), "漢字かな")

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            escape(None)
        with self.assertRaises(TypeError):
            escape(1)


class TestJapaneseAliases(unittest.TestCase):
    """日本語別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.ルビ, ruby)
        self.assertIs(日本語.ルビ文, ruby_text)
        self.assertIs(日本語.エスケープ, escape)


if __name__ == "__main__":
    unittest.main()
