"""strip_dangerous の単体テストです。"""

import importlib
import unittest

from jp_sanitize_text import strip_dangerous


# {
#   "責務": { "StripDangerousTest": "strip_dangerous の除去・保持・型の規則を検証する" },
#   "処理": ["script と style の除去を確かめる", "通常の文章と文字参照の保持を確かめる", "型の例外を確かめる"]
# }
class StripDangerousTest(unittest.TestCase):

    # {
    #   "責務": { "test_script_is_removed": "script 要素を内容ごと除くことを確かめる" },
    #   "処理": ["script を含む HTML を渡す", "前後の本文だけが残ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_script_is_removed(self):
        # script の内容とタグが消え、前後の本文だけが残る
        self.assertEqual(strip_dangerous("<p>a</p><script>alert(1)</script><p>b</p>"), "ab")

    # {
    #   "責務": { "test_script_content_with_tags_is_removed": "script の内容に含まれるタグも読み飛ばすことを確かめる" },
    #   "処理": ["script の内容に別のタグを含む HTML を渡す", "内容ごと消えることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_script_content_with_tags_is_removed(self):
        # script の中の <b> は文字として扱われ、閉じるまで残らない
        self.assertEqual(strip_dangerous("<script>var s = '<b>';</script>後"), "後")

    # {
    #   "責務": { "test_script_end_tag_is_case_insensitive": "大文字小文字が違う終了タグでも読み飛ばしが終わることを確かめる" },
    #   "処理": ["大文字と小文字が混ざった script を渡す", "後ろの本文だけが残ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_script_end_tag_is_case_insensitive(self):
        # 要素名の大文字小文字に関係なく読み飛ばしが終わる
        self.assertEqual(strip_dangerous("<SCRIPT>x</Script>y"), "y")

    # {
    #   "責務": { "test_unclosed_script_skips_to_end": "閉じていない script が入力の終わりまで読み飛ばされることを確かめる" },
    #   "処理": ["閉じていない script を渡す", "script 以降が残らないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_unclosed_script_skips_to_end(self):
        # 閉じ忘れの script は入力の終わりまで読み飛ばす
        self.assertEqual(strip_dangerous("a<script>x"), "a")

    # {
    #   "責務": { "test_style_is_removed": "style 要素を内容ごと除くことを確かめる" },
    #   "処理": ["style を含む HTML を渡す", "本文だけが残ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_style_is_removed(self):
        # style の内容とタグが消え、本文だけが残る
        self.assertEqual(strip_dangerous("<style>p{color:red}</style>本文"), "本文")

    # {
    #   "責務": { "test_other_tags_are_removed": "script と style 以外のタグを取り除き、テキストを残すことを確かめる" },
    #   "処理": ["タグを含む HTML を渡す", "タグが消えてテキストだけが残ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_other_tags_are_removed(self):
        # div や b のタグは消え、テキストは残る
        self.assertEqual(strip_dangerous("<div class='x'><b>太字</b>です</div>"), "太字です")

    # {
    #   "責務": { "test_plain_text_is_kept": "タグの無い通常の文章がそのまま残ることを確かめる" },
    #   "処理": ["日本語の文章を渡す", "同じ文字列が返ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_plain_text_is_kept(self):
        # タグが無い文章は改行を含めて変わらない
        text = "今日は良い天気です。\n改行もあります。"
        self.assertEqual(strip_dangerous(text), text)

    # {
    #   "責務": { "test_empty_string_returns_empty": "空文字列は空文字列として返ることを確かめる" },
    #   "処理": ["空文字列を渡す", "空文字列が返ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_string_returns_empty(self):
        # 空の入力は空の出力になる
        self.assertEqual(strip_dangerous(""), "")

    # {
    #   "責務": { "test_charrefs_are_kept": "名前付きと数値の文字参照が元の形で残ることを確かめる" },
    #   "処理": ["文字参照を含む HTML を渡す", "文字参照が変換されずに残ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_charrefs_are_kept(self):
        # &amp; や &#12354; は変換せず、そのままの形で残る
        self.assertEqual(
            strip_dangerous("A &amp; B &lt;tag&gt; &#12354; &#x3042;"),
            "A &amp; B &lt;tag&gt; &#12354; &#x3042;",
        )

    # {
    #   "責務": { "test_type_error_for_non_str": "str 以外の入力で TypeError が出ることを確かめる" },
    #   "処理": ["bytes、None、数値を順に渡す", "どれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_error_for_non_str(self):
        # str 以外は解析せずに TypeError を出す
        for value in (b"<p>x</p>", None, 123):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    strip_dangerous(value)

    # {
    #   "責務": { "test_japanese_alias_is_same_function": "日本語の別名が strip_dangerous と同じ関数を指すことを確かめる" },
    #   "処理": ["日本語.py を読み込む", "危険要素除去が strip_dangerous と同じ関数か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_japanese_alias_is_same_function(self):
        # 日本語の別名は同じ関数オブジェクトを指す
        module = importlib.import_module("日本語")
        self.assertIs(module.危険要素除去, strip_dangerous)


if __name__ == "__main__":
    unittest.main()
