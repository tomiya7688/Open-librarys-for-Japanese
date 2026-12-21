"""jp_readability の単体テスト（unittest。標準ライブラリのみ）。

設計書 docs/libraries/jp-readability.md のテスト方針を全部カバーする。
値は手計算の結果で、空白を除いた文字数を基準にしている。
"""

import importlib
import importlib.util
import os
import sys
import unittest

import jp_readability as jr

# このテストファイルのディレクトリ（パッケージの __init__.py と 日本語.py の場所）
_HERE = os.path.dirname(os.path.abspath(__file__))

# 特徴量の戻り値のキー（設計書の「返す項目」と同じ順）
_EXPECTED_KEYS = [
    "sentence_count",
    "mean_sentence_length",
    "kanji_ratio",
    "hiragana_ratio",
    "katakana_ratio",
    "comma_per_sentence",
]


class TextFeaturesSentenceTest(unittest.TestCase):
    """文の数に関するテスト。"""

    def test_one_sentence_with_terminator(self):
        # 「今日は晴れです。」は 1 文
        self.assertEqual(jr.text_features("今日は晴れです。")["sentence_count"], 1)

    def test_two_sentences(self):
        # 「ああ。いい。」は 2 文
        self.assertEqual(jr.text_features("ああ。いい。")["sentence_count"], 2)

    def test_exclamation_and_question_split(self):
        # 「！」「？」も文の区切り。「えっ」「本当」「はい」で 3 文
        self.assertEqual(jr.text_features("えっ！本当？はい。")["sentence_count"], 3)

    def test_newline_splits_sentences(self):
        # 改行で区切る。「一行目」「二行目」で 2 文
        self.assertEqual(jr.text_features("一行目\n二行目")["sentence_count"], 2)

    def test_trailing_text_without_terminator_is_a_sentence(self):
        # 末尾に区切りが無くても 1 文として数える
        self.assertEqual(jr.text_features("終わり")["sentence_count"], 1)

    def test_only_terminators_gives_zero_sentences(self):
        # 区切り記号だけなら文は 0。平均と文あたり読点は 0.0 になる
        result = jr.text_features("。")
        self.assertEqual(result["sentence_count"], 0)
        self.assertEqual(result["mean_sentence_length"], 0.0)
        self.assertEqual(result["comma_per_sentence"], 0.0)
        self.assertEqual(result["kanji_ratio"], 0.0)


class TextFeaturesMeanLengthTest(unittest.TestCase):
    """平均文字数に関するテスト。"""

    def test_mean_sentence_length(self):
        # 「今日は晴れです」は 7 文字、「明日は雨です」は 6 文字。平均は 6.5
        result = jr.text_features("今日は晴れです。明日は雨です。")
        self.assertAlmostEqual(result["mean_sentence_length"], 6.5)

    def test_whitespace_not_counted_in_length(self):
        # 全角の空白は数えない。「東京」は 2 文字
        result = jr.text_features("東\u3000京。")
        self.assertAlmostEqual(result["mean_sentence_length"], 2.0)

    def test_terminator_not_counted_in_length(self):
        # 「ああ」「いい」はそれぞれ 2 文字。句点は長さに含めない
        result = jr.text_features("ああ。いい。")
        self.assertAlmostEqual(result["mean_sentence_length"], 2.0)


class TextFeaturesRatioTest(unittest.TestCase):
    """字種の割合に関するテスト。"""

    def test_kanji_hiragana_katakana_ratio_mixed_kanji(self):
        # 「東京へ行く。」は空白を除いて 6 文字。漢字 3（東京行）、ひらがな 2（へ、く）
        result = jr.text_features("東京へ行く。")
        self.assertAlmostEqual(result["kanji_ratio"], 3 / 6)
        self.assertAlmostEqual(result["hiragana_ratio"], 2 / 6)
        self.assertAlmostEqual(result["katakana_ratio"], 0.0)

    def test_kanji_hiragana_katakana_ratio_with_katakana(self):
        # 「コーヒーを飲む。」は 8 文字。カタカナ 4（コ、ー、ヒ、ー）、ひらがな 2（を、む）、漢字 1（飲）
        result = jr.text_features("コーヒーを飲む。")
        self.assertAlmostEqual(result["katakana_ratio"], 4 / 8)
        self.assertAlmostEqual(result["hiragana_ratio"], 2 / 8)
        self.assertAlmostEqual(result["kanji_ratio"], 1 / 8)

    def test_whitespace_excluded_from_ratio_denominator(self):
        # 「東\u3000京。」は空白を除いて 3 文字。漢字 2 なので 2/3
        result = jr.text_features("東\u3000京。")
        self.assertAlmostEqual(result["kanji_ratio"], 2 / 3)

    def test_kanji_extension_and_compatibility_ranges(self):
        # 「㐀」（U+3400、拡張A）と「豈」（U+F900、互換漢字）は漢字として数える
        result = jr.text_features("㐀豈")
        self.assertAlmostEqual(result["kanji_ratio"], 1.0)


class TextFeaturesCommaTest(unittest.TestCase):
    """読点に関するテスト。"""

    def test_commas_in_one_sentence(self):
        # 読点 2 個、文 1 つ。文あたり 2.0
        result = jr.text_features("雨が降り、風が吹き、寒い。")
        self.assertAlmostEqual(result["comma_per_sentence"], 2.0)

    def test_commas_across_two_sentences(self):
        # 読点 2 個、文 2 つ。文あたり 1.0
        result = jr.text_features("はい、いいえ。そうです、ね。")
        self.assertAlmostEqual(result["comma_per_sentence"], 1.0)

    def test_no_comma(self):
        # 読点が無ければ 0.0
        result = jr.text_features("今日は晴れです。")
        self.assertAlmostEqual(result["comma_per_sentence"], 0.0)


class TextFeaturesValidationTest(unittest.TestCase):
    """入力の検査に関するテスト。"""

    def test_empty_string_raises_value_error(self):
        # 空文字は範囲外
        with self.assertRaises(ValueError):
            jr.text_features("")

    def test_spaces_only_raises_value_error(self):
        # 半角の空白だけは範囲外
        with self.assertRaises(ValueError):
            jr.text_features("   ")

    def test_mixed_whitespace_only_raises_value_error(self):
        # 全角の空白・タブ・改行だけも範囲外
        with self.assertRaises(ValueError):
            jr.text_features("\u3000\t\n")

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        for value in (None, b"abc", 123, ["文"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jr.text_features(value)

    def test_result_has_expected_keys(self):
        # 戻り値は設計書の 6 項目だけを持つ（総合点は含まない）
        result = jr.text_features("今日は晴れです。")
        self.assertEqual(list(result.keys()), _EXPECTED_KEYS)


class AliasAndPackageTest(unittest.TestCase):
    """日本語別名と、パッケージの再公開に関するテスト。"""

    def test_japanese_alias_is_same_function(self):
        # 日本語.py の 文章特徴 は text_features と同じ関数オブジェクト
        module = importlib.import_module("日本語")
        self.assertIs(module.文章特徴, jr.text_features)

    def test_package_reexports_english_name(self):
        # __init__.py が text_features を再公開している（パッケージとして読み込んで確かめる）
        spec = importlib.util.spec_from_file_location(
            "jp_readability_pkg",
            os.path.join(_HERE, "__init__.py"),
            submodule_search_locations=[_HERE],
        )
        package = importlib.util.module_from_spec(spec)
        # 相対 import が解決できるように、読み込み中だけ sys.modules に登録する
        sys.modules[spec.name] = package
        try:
            spec.loader.exec_module(package)
        finally:
            sys.modules.pop(spec.name, None)
        # パッケージ経由で読み込んだモジュールは別オブジェクトなので、名前と結果で確かめる
        self.assertEqual(package.text_features.__name__, "text_features")
        self.assertEqual(package.text_features("ああ。いい。"), jr.text_features("ああ。いい。"))
        self.assertEqual(package.__all__, ["text_features"])


if __name__ == "__main__":
    unittest.main()
