# jp_fisher_exact の単体テスト。手計算の値と Fraction による厳密値で照合する。
import importlib
import unittest
from fractions import Fraction

from jp_fisher_exact import fisher_exact


# {
#   "責務": {"TestFisherExact": "fisher_exact の計算結果・無限大・例外・別名の一致を検証する"},
#   "処理": [
#     "手計算の例 [[3,1],[1,3]] の両側 p 値とオッズ比を照合する",
#     "Fraction で求めた厳密値と float の結果が一致することを確かめる",
#     "独立な表で p 値が 1 になることを確かめる",
#     "b または c が 0 のとき、オッズ比が無限大になることを確かめる",
#     "周辺度数 0、形の誤り、型の誤りが例外になることを確かめる",
#     "日本語の別名が英語名と同じ関数を指すことを確かめる"
#   ],
#   "補足": ["テストの期待値は、超幾何分布の確率を手で求めた値か Fraction の厳密値である"]
# }
class TestFisherExact(unittest.TestCase):

    # 手計算の例 [[3,1],[1,3]] では、観測確率以下の確率の和が 34/70 になる
    def test_hand_example_two_sided_p(self):
        odds, p = fisher_exact([[3, 1], [1, 3]])
        # 手計算の p 値 34/70 と一致すること
        self.assertAlmostEqual(p, 34 / 70)
        self.assertAlmostEqual(p, 17 / 35)
        # Fraction で求めた厳密値とも一致すること（丸め誤差を含まない比較）
        self.assertEqual(Fraction(p).limit_denominator(1000), Fraction(34, 70))

    # オッズ比は (3·3)/(1·1) = 9
    def test_hand_example_odds_ratio(self):
        odds, _ = fisher_exact([[3, 1], [1, 3]])
        self.assertEqual(odds, 9.0)

    # 戻り値は (float, float) の 2 要素の tuple である
    def test_return_is_pair_of_floats(self):
        result = fisher_exact([[3, 1], [1, 3]])
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], float)
        self.assertIsInstance(result[1], float)

    # 独立な表（比率が同じ）では p 値が 1 になる
    def test_independent_table_p_is_one(self):
        _, p = fisher_exact([[10, 10], [10, 10]])
        self.assertEqual(p, 1.0)

    # 最小の表 [[1,1],[1,1]] でも p 値は 1 になる
    def test_smallest_independent_table_p_is_one(self):
        _, p = fisher_exact([[1, 1], [1, 1]])
        self.assertEqual(p, 1.0)

    # 手計算: [[2,0],[1,3]] の p 値は (4+4)/20 = 0.4 である
    def test_p_value_with_zero_cell(self):
        _, p = fisher_exact([[2, 0], [1, 3]])
        self.assertAlmostEqual(p, 0.4)

    # b = 0 のとき、オッズ比は無限大になる
    def test_odds_ratio_infinite_when_b_is_zero(self):
        odds, _ = fisher_exact([[2, 0], [1, 3]])
        self.assertEqual(odds, float("inf"))

    # c = 0 のとき、オッズ比は無限大になる
    def test_odds_ratio_infinite_when_c_is_zero(self):
        odds, p = fisher_exact([[2, 1], [0, 3]])
        self.assertEqual(odds, float("inf"))
        # 手計算: (3+3)/15 = 0.4
        self.assertAlmostEqual(p, 0.4)

    # a·d が 0 で b または c が 0 の場合でも、a·d が 0 なら有限のオッズ比 0 になる
    def test_odds_ratio_zero_when_a_d_zero(self):
        odds, _ = fisher_exact([[0, 2], [1, 0]])
        self.assertEqual(odds, 0.0)

    # 行の周辺度数に 0 がある表は ValueError になる
    def test_zero_row_margin_raises_value_error(self):
        with self.assertRaises(ValueError):
            fisher_exact([[0, 0], [1, 2]])

    # 列の周辺度数に 0 がある表は ValueError になる
    def test_zero_column_margin_raises_value_error(self):
        with self.assertRaises(ValueError):
            fisher_exact([[1, 0], [1, 0]])

    # 行数が 2 でない表は ValueError になる
    def test_wrong_row_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            fisher_exact([[1, 2]])
        with self.assertRaises(ValueError):
            fisher_exact([[1, 2], [3, 4], [5, 6]])

    # 列数が 2 でない表は ValueError になる
    def test_wrong_column_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            fisher_exact([[1, 2, 3], [4, 5, 6]])
        with self.assertRaises(ValueError):
            fisher_exact([[1, 2], [3]])

    # 負の要素は ValueError になる
    def test_negative_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            fisher_exact([[-1, 1], [1, 1]])

    # bool の要素は TypeError になる
    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            fisher_exact([[True, 0], [0, 1]])

    # 整数でない要素（float）は TypeError になる
    def test_float_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            fisher_exact([[1.0, 0], [0, 1]])

    # 文字列の要素は TypeError になる
    def test_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            fisher_exact([["1", 0], [0, 1]])

    # list でも tuple でもない表は TypeError になる
    def test_non_sequence_table_raises_type_error(self):
        with self.assertRaises(TypeError):
            fisher_exact(5)

    # tuple のネストも受け付け、list と同じ結果になる
    def test_tuple_input_matches_list_input(self):
        self.assertEqual(fisher_exact(((3, 1), (1, 3))), fisher_exact([[3, 1], [1, 3]]))

    # 日本語の別名は英語名と同じ関数を指す
    def test_japanese_alias_is_same_function(self):
        alias_module = importlib.import_module("日本語")
        self.assertIs(alias_module.フィッシャーの正確検定, fisher_exact)
        self.assertEqual(
            alias_module.フィッシャーの正確検定([[3, 1], [1, 3]]),
            fisher_exact([[3, 1], [1, 3]]),
        )


if __name__ == "__main__":
    unittest.main()
