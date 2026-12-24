"""jp_pearson_chi2 の単体テスト。"""

import importlib
import math
import unittest

from jp_pearson_chi2 import chi2_independence
from jp_pearson_chi2 import _upper_regularized_gamma


# {
#   "責務": {"Chi2IndependenceTest": "カイ二乗独立性検定の統計量・自由度・p 値と例外を検証する"},
#   "処理": [
#     "手計算の例と照合する",
#     "独立な表で統計量 0 になることを確認する",
#     "既知の p 値と概ね一致することを確認する",
#     "不正な表と型で例外が出ることを確認する"
#   ],
#   "フィールド": {},
#   "補足": ["テスト対象は英語名の chi2_independence と、p 値計算の内部関数"]
# }
class Chi2IndependenceTest(unittest.TestCase):

    # {
    #   "責務": {"test_hand_calculated_2x2": "2 行 2 列の手計算の例と照合する"},
    #   "処理": [
    #     "E = 行和 × 列和 / 総数 を手で求めた値と比べる",
    #     "統計量は 100 × (400 − 600)² / (30 × 70 × 40 × 60) = 50/63 となる",
    #     "自由度 1 の p 値は erfc(sqrt(χ²/2)) と一致する"
    #   ],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": ["自由度 1 のカイ二乗分布の上側確率は erfc(sqrt(x/2)) と一致する"]
    # }
    def test_hand_calculated_2x2(self):
        # 手計算: 行和 30, 70、列和 40, 60、総数 100 より E = 12, 18, 28, 42
        stat, df, p = chi2_independence([[10, 20], [30, 40]])
        self.assertAlmostEqual(stat, 50.0 / 63.0, places=9)
        self.assertEqual(df, 1)
        self.assertAlmostEqual(p, math.erfc(math.sqrt(stat / 2.0)), places=9)
        self.assertIsInstance(stat, float)
        self.assertIsInstance(df, int)
        self.assertIsInstance(p, float)

    # {
    #   "責務": {"test_independent_table_gives_zero": "独立な表で統計量 0 と p 値 1 になることを確認する"},
    #   "処理": ["各行が同じ比率の表を検定する", "統計量が 0、p 値が 1 であることを確認する"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": ["観測と期待が一致するため、差の二乗和は 0 になる"]
    # }
    def test_independent_table_gives_zero(self):
        stat, df, p = chi2_independence([[10, 20], [20, 40]])
        self.assertAlmostEqual(stat, 0.0, places=12)
        self.assertEqual(df, 1)
        self.assertAlmostEqual(p, 1.0, places=12)

    # {
    #   "責務": {"test_critical_value_p_about_0_05": "自由度 1 で χ² = 3.841 のとき p ≈ 0.05 となることを確認する"},
    #   "処理": ["p 値計算の内部関数に Q(1/2, 3.841/2) を渡す", "0.05 との差が 1e-3 未満か確認する"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": ["3.841 は自由度 1 の 5% 臨界値として知られる"]
    # }
    def test_critical_value_p_about_0_05(self):
        p = _upper_regularized_gamma(0.5, 3.841 / 2.0)
        self.assertLess(abs(p - 0.05), 1e-3)

    # {
    #   "責務": {"test_df2_exact_value": "自由度 2 の既知の解析解 exp(−χ²/2) と照合する"},
    #   "処理": [
    #     "2 行 3 列の表 [[10, 20, 30], [30, 20, 10]] を検定する",
    #     "統計量 20、自由度 2 を確認する",
    #     "p 値が exp(−10) と相対誤差 1e-9 で一致することを確認する"
    #   ],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": ["各期待度数は 20 で、差の二乗和は 4 × 5 = 20 になる"]
    # }
    def test_df2_exact_value(self):
        stat, df, p = chi2_independence([[10, 20, 30], [30, 20, 10]])
        self.assertAlmostEqual(stat, 20.0, places=9)
        self.assertEqual(df, 2)
        self.assertAlmostEqual(p / math.exp(-10.0), 1.0, places=9)

    # {
    #   "責務": {"test_gamma_identity_for_a_1": "Q(1, x) = exp(−x) を級数と連分数の両方の領域で確認する"},
    #   "処理": ["x が a + 1 未満の領域（級数）と以上の領域（連分数）の値を比べる"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": ["a = 1 の上側不完全ガンマ関数は指数関数と一致する"]
    # }
    def test_gamma_identity_for_a_1(self):
        for x in (0.1, 0.5, 1.0, 3.0, 5.0, 12.0):
            with self.subTest(x=x):
                self.assertAlmostEqual(
                    _upper_regularized_gamma(1.0, x) / math.exp(-x), 1.0, places=9
                )

    # {
    #   "責務": {"test_invalid_shapes": "行数・列数・行の長さが不正な表で ValueError になることを確認する"},
    #   "処理": ["1 行、1 列、空、行の長さの不揃い、2 行 1 列の表を検定する"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {"ValueError": "期待される例外"},
    #   "補足": []
    # }
    def test_invalid_shapes(self):
        cases = [
            [[1, 2]],
            [[1], [2]],
            [],
            [[1, 2], [3]],
            [[1, 2, 3], [4, 5]],
        ]
        for table in cases:
            with self.subTest(table=table):
                with self.assertRaises(ValueError):
                    chi2_independence(table)

    # {
    #   "責務": {"test_invalid_values": "負の要素と周辺度数の 0 で ValueError になることを確認する"},
    #   "処理": ["負の要素を検定する", "行和または列和が 0 の表を検定する"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {"ValueError": "期待される例外"},
    #   "補足": []
    # }
    def test_invalid_values(self):
        with self.assertRaises(ValueError):
            chi2_independence([[1, -2], [3, 4]])
        with self.assertRaises(ValueError):
            chi2_independence([[0, 0], [1, 2]])
        with self.assertRaises(ValueError):
            chi2_independence([[0, 1], [0, 2]])

    # {
    #   "責務": {"test_invalid_types": "bool・非整数・非リストの入力で TypeError になることを確認する"},
    #   "処理": ["bool、float、str の要素と、リスト以外の table を検定する"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {"TypeError": "期待される例外"},
    #   "補足": ["bool は int の派生型だが、度数としては拒否する"]
    # }
    def test_invalid_types(self):
        cases = [
            [[True, 2], [3, 4]],
            [[1.0, 2], [3, 4]],
            [[1, "2"], [3, 4]],
            [[None, 2], [3, 4]],
            5,
            "ab",
            [1, 2],
        ]
        for table in cases:
            with self.subTest(table=table):
                with self.assertRaises(TypeError):
                    chi2_independence(table)

    # {
    #   "責務": {"test_tuple_input": "タプルの入力も list と同じ結果になることを確認する"},
    #   "処理": ["list と tuple で同じ表を検定し、結果を比べる"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_tuple_input(self):
        self.assertEqual(
            chi2_independence(((10, 20), (30, 40))),
            chi2_independence([[10, 20], [30, 40]]),
        )


# {
#   "責務": {"JapaneseAliasTest": "日本語の別名が英語名と同じ関数を指すことを検証する"},
#   "処理": ["日本語モジュールを読み込み、別名の同一性を確認する"],
#   "フィールド": {},
#   "補足": []
# }
class JapaneseAliasTest(unittest.TestCase):

    # {
    #   "責務": {"test_alias_is_same_function": "カイ二乗独立性検定が chi2_independence と同一であることを確認する"},
    #   "処理": ["日本語モジュールから別名を取り出し、同一オブジェクトか比べる"],
    #   "引数": {"self": "テストケース"},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_alias_is_same_function(self):
        module = importlib.import_module("日本語")
        self.assertIs(module.カイ二乗独立性検定, chi2_independence)


if __name__ == "__main__":
    unittest.main()
