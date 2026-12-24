# jp_compression_ratio の単体テストです。
# 実行: python3 -I -m unittest discover -s Python/original/jp_compression_ratio -p "test_*.py" -v

import importlib.util
import os
import random
import sys
import unittest

from jp_compression_ratio import compression_ratio, normalized_compression_distance
import 日本語

# テスト用の文章（無関係な2つと、少し変えた類似の文章）です。
_BASE_TEXT = (
    "吾輩は猫である。名前はまだ無い。どこで生れたかとんと見当がつかぬ。"
    "何でも薄暗いじめじめした所でニャーニャー泣いていた事だけは記憶している。"
    "吾輩はここで始めて人間というものを見た。"
)
_SIMILAR_TEXT = _BASE_TEXT.replace("猫", "犬").replace("薄暗い", "明るい")
_UNRELATED_TEXT = (
    "量子力学では観測によって波動関数が収縮するとされ、その解釈は今も議論が続いている。"
    "シュレーディンガー方程式は時間発展を記述し、エネルギー固有値の問題を導く。"
    "測定問題は古典的な確率とどう結び付くのかという点で哲学者も関心を寄せてきた。"
)


# {
#   "責務": {"CompressionRatioTest": "compression_ratio の値と引数検証を確認する"},
#   "処理": ["繰り返し文字列の圧縮率が小さいことを確認する", "空文字の規則値を確認する", "不正な引数の例外を確認する"],
#   "補足": ["値の比較は大小関係と範囲で行い、zlib の実装差に依存する具体値は使わない"]
# }
class CompressionRatioTest(unittest.TestCase):
    # 同じ文字列を繰り返すと、ランダムに近い文字列より圧縮率が小さくなることを確認する
    def test_repeated_text_has_smaller_ratio(self):
        repeated = "あいうえお" * 200
        rng = random.Random(0)
        varied = "".join(chr(rng.randint(0x3041, 0x3093)) for _ in range(1000))
        self.assertLess(compression_ratio(repeated), compression_ratio(varied))

    # 圧縮率は float で、0より大きく、おおむね1以下になることを確認する
    def test_result_is_float_and_positive(self):
        ratio = compression_ratio(_BASE_TEXT)
        self.assertIsInstance(ratio, float)
        self.assertGreater(ratio, 0.0)
        self.assertLessEqual(ratio, 1.5)

    # 空文字の圧縮率は規則値の 1.0 であることを確認する
    def test_empty_text_returns_one(self):
        self.assertEqual(compression_ratio(""), 1.0)

    # 既定の level は 9 で、明示した 9 と同じ値になることを確認する
    def test_default_level_is_nine(self):
        self.assertEqual(compression_ratio(_BASE_TEXT), compression_ratio(_BASE_TEXT, level=9))

    # level 0〜9 の境界値が受け付けられることを確認する
    def test_level_boundaries_are_accepted(self):
        for level in (0, 9):
            self.assertIsInstance(compression_ratio(_BASE_TEXT, level=level), float)

    # str 以外を渡すと TypeError になることを確認する
    def test_text_type_error(self):
        for value in (123, None, b"abc", ["a"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    compression_ratio(value)

    # level が int 以外（bool を含む）なら TypeError になることを確認する
    def test_level_type_error(self):
        for level in ("9", 9.0, None, True):
            with self.subTest(level=level):
                with self.assertRaises(TypeError):
                    compression_ratio(_BASE_TEXT, level=level)

    # level が 0〜9 の外なら ValueError になることを確認する
    def test_level_value_error(self):
        for level in (-1, 10):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    compression_ratio(_BASE_TEXT, level=level)

    # UTF-8 にできないサロゲート文字は ValueError になることを確認する
    def test_surrogate_text_value_error(self):
        with self.assertRaises(ValueError):
            compression_ratio("\ud800")


# {
#   "責務": {"NormalizedCompressionDistanceTest": "normalized_compression_distance の値と引数検証を確認する"},
#   "処理": ["似た文章同士の NCD が無関係な文章より小さいことを確認する", "同一文字列の NCD が小さいことを確認する", "空文字の扱いと不正な引数の例外を確認する"],
#   "補足": ["値の比較は大小関係で行い、zlib の実装差に依存する具体値は使わない"]
# }
class NormalizedCompressionDistanceTest(unittest.TestCase):
    # 同じ文章同士の NCD が、無関係な文章より小さいことを確認する
    def test_similar_text_is_closer_than_unrelated(self):
        similar = normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT)
        unrelated = normalized_compression_distance(_BASE_TEXT, _UNRELATED_TEXT)
        self.assertLess(similar, unrelated)

    # 同一の文字列同士の NCD が、無関係な文章との NCD より小さいことを確認する
    def test_identical_text_is_closer_than_unrelated(self):
        same = normalized_compression_distance(_BASE_TEXT, _BASE_TEXT)
        unrelated = normalized_compression_distance(_BASE_TEXT, _UNRELATED_TEXT)
        self.assertLess(same, unrelated)

    # 両方が空なら 0.0 になることを確認する
    def test_both_empty_returns_zero(self):
        self.assertEqual(normalized_compression_distance("", ""), 0.0)

    # 片方だけ空でも例外にならず、float が返ることを確認する
    def test_one_empty_returns_float(self):
        self.assertIsInstance(normalized_compression_distance("", _BASE_TEXT), float)
        self.assertIsInstance(normalized_compression_distance(_BASE_TEXT, ""), float)

    # 順序を入れ替えた値も無関係な文章より小さい近さを保つことを確認する（厳密な対称性は zlib の連結順に依存するため確認しない）
    def test_swapped_order_keeps_closeness(self):
        ab = normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT)
        ba = normalized_compression_distance(_SIMILAR_TEXT, _BASE_TEXT)
        unrelated = normalized_compression_distance(_BASE_TEXT, _UNRELATED_TEXT)
        self.assertLess(ab, unrelated)
        self.assertLess(ba, unrelated)

    # str 以外を渡すと TypeError になることを確認する
    def test_text_type_error(self):
        with self.assertRaises(TypeError):
            normalized_compression_distance(_BASE_TEXT, 1)
        with self.assertRaises(TypeError):
            normalized_compression_distance(b"a", _BASE_TEXT)

    # level の型と範囲の例外を確認する
    def test_level_errors(self):
        with self.assertRaises(TypeError):
            normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT, level="9")
        with self.assertRaises(ValueError):
            normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT, level=10)


# {
#   "責務": {"JapaneseAliasTest": "日本語の別名が英語名と同じ関数オブジェクトであることを確認する"},
#   "処理": ["別名と英語名の同一性を確認する", "別名で呼んだ結果が英語名と一致することを確認する"]
# }
class JapaneseAliasTest(unittest.TestCase):
    # 圧縮率が compression_ratio と同一のオブジェクトであることを確認する
    def test_alias_compression_ratio_is_same_object(self):
        self.assertIs(日本語.圧縮率, compression_ratio)

    # 正規化圧縮距離が normalized_compression_distance と同一のオブジェクトであることを確認する
    def test_alias_ncd_is_same_object(self):
        self.assertIs(日本語.正規化圧縮距離, normalized_compression_distance)

    # 別名で呼んだ結果が英語名と一致することを確認する
    def test_alias_returns_same_value(self):
        self.assertEqual(日本語.圧縮率(_BASE_TEXT), compression_ratio(_BASE_TEXT))


# {
#   "責務": {"PackageExportTest": "__init__.py が英語名の2関数を再公開していることを確認する"},
#   "処理": ["__init__.py をパッケージ名付きで読み込む", "再公開された名前と __all__ を確認する", "再公開された関数で結果が得られることを確認する"],
#   "補足": ["ディレクトリを sys.path に置く実行方法でも、相対インポートを使うパッケージとして読み込む"]
# }
class PackageExportTest(unittest.TestCase):
    # __init__.py を jp_cr_pkg という名前のパッケージとして読み込み、再公開の内容を確認する
    def test_init_reexports_english_names(self):
        here = os.path.dirname(os.path.abspath(__file__))
        spec = importlib.util.spec_from_file_location(
            "jp_cr_pkg",
            os.path.join(here, "__init__.py"),
            submodule_search_locations=[here],
        )
        pkg = importlib.util.module_from_spec(spec)
        sys.modules["jp_cr_pkg"] = pkg
        try:
            spec.loader.exec_module(pkg)
        finally:
            sys.modules.pop("jp_cr_pkg", None)
        self.assertEqual(
            sorted(pkg.__all__),
            ["compression_ratio", "normalized_compression_distance"],
        )
        self.assertEqual(pkg.compression_ratio(_BASE_TEXT), compression_ratio(_BASE_TEXT))
        self.assertEqual(
            pkg.normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT),
            normalized_compression_distance(_BASE_TEXT, _SIMILAR_TEXT),
        )


if __name__ == "__main__":
    unittest.main()
