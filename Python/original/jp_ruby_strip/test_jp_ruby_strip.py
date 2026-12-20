"""jp_ruby_strip の単体テスト（unittest）。

期待値は、設計書の規則（ruby の本文と rt・rp の扱い、ruby 以外のタグは残すこと）から
手で書いた値だけを使う。
"""

import unittest

from jp_ruby_strip import extract_ruby, strip_ruby
import 日本語


class TestStripRuby(unittest.TestCase):
    """strip_ruby（ルビを除いて本文を残す）を確かめるテスト。"""

    def test_removes_rt_keeps_base(self):
        # 設計書の基本の形: 本文だけが残り、rt の中身（ルビ）は消える
        self.assertEqual(strip_ruby("<ruby>漢字<rt>かんじ</rt></ruby>"), "漢字")

    def test_removes_rp_content(self):
        # rp の中身（括弧）は本文に残らない
        result = strip_ruby("<ruby>漢字<rp>（</rp><rt>かんじ</rt><rp>）</rp></ruby>")
        self.assertEqual(result, "漢字")
        self.assertNotIn("（", result)
        self.assertNotIn("）", result)

    def test_rb_form(self):
        # rb で囲んだ本文の形でも、本文だけが残る
        self.assertEqual(
            strip_ruby("<ruby><rb>漢字</rb><rp>(</rp><rt>かんじ</rt><rp>)</rp></ruby>"),
            "漢字",
        )

    def test_keeps_other_tags(self):
        # ruby 以外のタグは変更せずに残す
        self.assertEqual(
            strip_ruby("<b>太字</b>の<ruby>漢字<rt>かんじ</rt></ruby>です"),
            "<b>太字</b>の漢字です",
        )

    def test_tags_inside_base_are_kept(self):
        # 本文の中にあるタグ（ruby の注釈ではない）は残る
        self.assertEqual(strip_ruby("<ruby><b>漢</b><rt>か</rt></ruby>"), "<b>漢</b>")

    def test_rt_with_inner_tags_removed(self):
        # rt の中にタグがあっても、rt の中身ごと消える
        self.assertEqual(strip_ruby("<ruby>漢<rt><b>か</b></rt></ruby>"), "漢")

    def test_multiple_rubies(self):
        # 複数の ruby がそれぞれ処理される
        self.assertEqual(
            strip_ruby("<ruby>東<rt>とう</rt></ruby>京<ruby>都<rt>と</rt></ruby>"),
            "東京都",
        )

    def test_entities_are_kept_raw(self):
        # 実体参照は元の書き方のまま残す（タグとして出ない）
        self.assertEqual(strip_ruby("<p>A &amp; B</p>"), "<p>A &amp; B</p>")
        self.assertEqual(strip_ruby("<ruby>&lt;b&gt;<rt>x</rt></ruby>"), "&lt;b&gt;")

    def test_void_and_comment_kept(self):
        # void 要素・自己終了要素・コメントは、元の書き方のまま残す
        self.assertEqual(strip_ruby("<p>a<br>b<!-- c --></p>"), "<p>a<br>b<!-- c --></p>")
        self.assertEqual(strip_ruby('<img src="x.png"/>'), '<img src="x.png"/>')

    def test_no_ruby_is_unchanged(self):
        # ruby が無い入力は、そのまま同じ文字列になる
        html_text = '<div class="x">テキスト &amp; <span>本文</span></div>'
        self.assertEqual(strip_ruby(html_text), html_text)

    def test_empty_string(self):
        # 空文字列は空文字列を返す
        self.assertEqual(strip_ruby(""), "")

    def test_stray_end_tag_outside_ruby_kept(self):
        # ruby の外にある対応しない終了タグは、そのまま残す
        self.assertEqual(strip_ruby("<p>x</p></ruby>"), "<p>x</p></ruby>")

    def test_unclosed_ruby_raises_value_error(self):
        # 終了タグのない ruby は ValueError
        with self.assertRaises(ValueError):
            strip_ruby("<ruby>漢字<rt>かんじ</rt>")
        with self.assertRaises(ValueError):
            strip_ruby("<ruby>漢字")
        # 親の終了タグで暗黙に閉じられた ruby も ValueError
        with self.assertRaises(ValueError):
            strip_ruby("<div><ruby>漢</div>")

    def test_non_str_raises_type_error(self):
        # str 以外（None・bytes・数値）は TypeError
        with self.assertRaises(TypeError):
            strip_ruby(None)
        with self.assertRaises(TypeError):
            strip_ruby(b"<ruby>a<rt>b</rt></ruby>")
        with self.assertRaises(TypeError):
            strip_ruby(1)


class TestExtractRuby(unittest.TestCase):
    """extract_ruby（(本文, ルビ) の組を返す）を確かめるテスト。"""

    def test_basic_pair(self):
        # 設計書の基本の形: (漢字, かんじ) が返る
        self.assertEqual(extract_ruby("<ruby>漢字<rt>かんじ</rt></ruby>"), [("漢字", "かんじ")])

    def test_rp_excluded_from_pair(self):
        # rp の中身（括弧）は本文にもルビにも入らない
        self.assertEqual(
            extract_ruby("<ruby>漢字<rp>（</rp><rt>かんじ</rt><rp>）</rp></ruby>"),
            [("漢字", "かんじ")],
        )

    def test_rb_form(self):
        # rb で囲んだ本文の形でも、rb の中身が本文になる
        self.assertEqual(
            extract_ruby("<ruby><rb>漢字</rb><rp>(</rp><rt>かんじ</rt><rp>)</rp></ruby>"),
            [("漢字", "かんじ")],
        )

    def test_multiple_pairs_in_order(self):
        # 出現順に組が並ぶ
        self.assertEqual(
            extract_ruby("<ruby>東<rt>とう</rt></ruby>京<ruby>都<rt>と</rt></ruby>"),
            [("東", "とう"), ("都", "と")],
        )

    def test_no_ruby_gives_empty_list(self):
        # ruby が無ければ空のリスト
        self.assertEqual(extract_ruby("<p>x</p>"), [])
        self.assertEqual(extract_ruby(""), [])

    def test_ruby_without_rt_has_empty_reading(self):
        # rt が無い ruby は、ルビが空文字列の組になる
        self.assertEqual(extract_ruby("<ruby>漢字</ruby>"), [("漢字", "")])

    def test_entities_decoded(self):
        # 実体参照は文字に戻して返す
        self.assertEqual(
            extract_ruby("<ruby>A &amp; B<rt>x&amp;y</rt></ruby>"),
            [("A & B", "x&y")],
        )

    def test_tags_in_base_flattened_to_text(self):
        # 本文の中のタグは取り除き、文字だけを本文にする
        self.assertEqual(
            extract_ruby("<ruby><b>漢</b>字<rt>かん</rt></ruby>"),
            [("漢字", "かん")],
        )

    def test_nested_ruby_in_rb(self):
        # 外側の ruby を先に、入れ子の ruby を後に返す
        self.assertEqual(
            extract_ruby("<ruby><rb>東<ruby>京<rt>きょう</rt></ruby></rb><rt>とう</rt></ruby>"),
            [("東京", "とう"), ("京", "きょう")],
        )

    def test_unclosed_ruby_raises_value_error(self):
        # 終了タグのない ruby は ValueError
        with self.assertRaises(ValueError):
            extract_ruby("<ruby>漢字<rt>かんじ</rt>")
        with self.assertRaises(ValueError):
            extract_ruby("<div><ruby>漢</div>")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            extract_ruby(None)
        with self.assertRaises(TypeError):
            extract_ruby(b"<ruby>a<rt>b</rt></ruby>")
        with self.assertRaises(TypeError):
            extract_ruby(1)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数オブジェクトであることを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は英語名と同じ関数を指す
        self.assertIs(日本語.ルビ除去, strip_ruby)
        self.assertIs(日本語.ルビ抽出, extract_ruby)

    def test_alias_behaves_like_english_name(self):
        # 別名で呼んでも同じ結果になる
        self.assertEqual(日本語.ルビ除去("<ruby>漢字<rt>かんじ</rt></ruby>"), "漢字")
        self.assertEqual(日本語.ルビ抽出("<ruby>漢字<rt>かんじ</rt></ruby>"), [("漢字", "かんじ")])


if __name__ == "__main__":
    unittest.main()
