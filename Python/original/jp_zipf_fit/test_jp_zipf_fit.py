"""jp_zipf_fit の単体テスト（unittest）。

期待値は、設計書の規則と式から手計算した値、または理想的な列の性質だけを書く。
"""

import os
import sys
import unittest

# 親フォルダをパスの先頭に置き、パッケージ jp_zipf_fit として読み込む
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import jp_zipf_fit as pkg  # noqa: E402
from jp_zipf_fit import zipf_fit, rank_frequency  # noqa: E402
from jp_zipf_fit import jp_zipf_fit as core  # noqa: E402
import jp_zipf_fit.日本語 as ja  # noqa: E402


def _ideal_zipf_text(n_types: int = 30, scale: int = 10000) -> str:
    # 順位 k の文字の頻度を round(scale / k) にした文字列を作る（理想的な Zipf 列）
    parts = []
    for k in range(1, n_types + 1):
        parts.append(chr(0x4E00 + k) * round(scale / k))
    return "".join(parts)


class TestZipfFit(unittest.TestCase):
    """ジップ当てはめ（zipf_fit）を確かめるテスト。"""

    def test_ideal_zipf_slope_is_near_minus_one(self):
        # 頻度が 1/順位 に比例する列なら、傾きは -1 に近い
        result = zipf_fit(_ideal_zipf_text())
        self.assertAlmostEqual(result["s"], -1.0, delta=0.05)
        # 理想列はほぼ直線に乗るので、決定係数も 1 に近い
        self.assertGreater(result["r2"], 0.99)

    def test_two_points_fit_exactly(self):
        # 「aab」は頻度 2 と 1 の 2 点なので、直線は必ず通る
        # 順位 1 の log 頻度 log2、順位 2 の log 頻度 log1 = 0 から傾きは -1
        result = zipf_fit("aab")
        self.assertAlmostEqual(result["s"], -1.0, places=12)
        self.assertAlmostEqual(result["intercept"], 0.6931471805599453, places=12)
        self.assertAlmostEqual(result["r2"], 1.0, places=12)

    def test_same_frequency_gives_zero_slope_and_r2_one(self):
        # 5 種類が同じ 10 回ずつなら、傾きは 0 に近く、決定係数は 1.0（水平線の完全な当てはまり）
        result = zipf_fit("abcde" * 10)
        self.assertAlmostEqual(result["s"], 0.0, places=9)
        self.assertEqual(result["r2"], 1.0)

    def test_r2_is_between_zero_and_one_for_imperfect_fit(self):
        # 理想列でない文字列は、決定係数が 1 未満になる
        result = zipf_fit("aaaabbc")
        self.assertLess(result["r2"], 1.0)
        self.assertGreaterEqual(result["r2"], 0.0)

    def test_result_has_expected_keys(self):
        # 戻り値は s・intercept・r2 の 3 つを持つ dict
        result = zipf_fit("aab")
        self.assertEqual(set(result.keys()), {"s", "intercept", "r2"})

    def test_one_kind_raises_value_error(self):
        # 文字が 1 種類では傾きが定まらないので ValueError
        with self.assertRaises(ValueError):
            zipf_fit("aaaa")
        with self.assertRaises(ValueError):
            zipf_fit("あああ")

    def test_empty_string_raises_value_error(self):
        # 空文字は 0 種類なので ValueError
        with self.assertRaises(ValueError):
            zipf_fit("")

    def test_non_str_raises_type_error(self):
        # str 以外（bytes・数・None・list を含む）は TypeError
        for value in (b"abc", 123, None, ["a", "b"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    zipf_fit(value)


class TestRankFrequency(unittest.TestCase):
    """順位頻度（rank_frequency）を確かめるテスト。"""

    def test_sorted_by_frequency_descending(self):
        # 頻度の降順に並び、順位は 1 から連番になる
        result = rank_frequency("cbaa")
        self.assertEqual(result, [(1, 2), (2, 1), (3, 1)])

    def test_frequencies_are_non_increasing(self):
        # 理想列でも、頻度は順位とともに減らない（降順）
        result = rank_frequency(_ideal_zipf_text(n_types=10, scale=100))
        freqs = [freq for _, freq in result]
        self.assertEqual(freqs, sorted(freqs, reverse=True))
        self.assertEqual([rank for rank, _ in result], list(range(1, 11)))

    def test_ties_are_ordered_by_codepoint(self):
        # 同点の文字はコードポイント順（a, b, c の順）に順位が割り当てられる
        # 結果は (順位, 頻度) なので、割り当ての順は内部の _sorted_counts で確かめる
        self.assertEqual(
            core._sorted_counts("cba"),
            [("a", 1), ("b", 1), ("c", 1)],
        )
        self.assertEqual(rank_frequency("cba"), [(1, 1), (2, 1), (3, 1)])

    def test_ties_with_higher_frequency_first(self):
        # 頻度の高い文字が先、同点は文字のコードポイント順
        self.assertEqual(
            core._sorted_counts("zzyyxw"),
            [("y", 2), ("z", 2), ("w", 1), ("x", 1)],
        )
        self.assertEqual(rank_frequency("zzyyxw"), [(1, 2), (2, 2), (3, 1), (4, 1)])

    def test_empty_string_returns_empty_list(self):
        # 空文字は順位を持たないので空の list
        self.assertEqual(rank_frequency(""), [])

    def test_non_str_raises_type_error(self):
        # str 以外は TypeError
        for value in (b"abc", 123, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    rank_frequency(value)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）を確かめるテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(ja.ジップ当てはめ, zipf_fit)
        self.assertIs(ja.順位頻度, rank_frequency)

    def test_package_reexports_english_names(self):
        # パッケージ直下から英語名を import できる
        self.assertIs(pkg.zipf_fit, core.zipf_fit)
        self.assertIs(pkg.rank_frequency, core.rank_frequency)


if __name__ == "__main__":
    unittest.main()
