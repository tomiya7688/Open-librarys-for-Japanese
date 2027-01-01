"""jp_nmf の単体テスト（unittest）。

期待値は、設計書の規則（誤差の単調減少・低ランク行列の再構成・負の入力の拒否）から求めた値だけを書く。
"""

import math
import unittest

from jp_nmf import nmf_error, nmf_factorize
import 日本語


def low_rank_matrix():
    # 2 成分の非負の積で作った 3 × 4 の行列（真のランクは 2）
    W0 = [[1.0, 0.5], [0.2, 1.0], [0.7, 0.3]]
    H0 = [[1.0, 2.0, 0.5, 1.5], [0.3, 0.1, 2.0, 1.0]]
    V = [[sum(W0[i][k] * H0[k][j] for k in range(2)) for j in range(4)] for i in range(3)]
    return V


class TestFactorization(unittest.TestCase):
    """分解の結果の形・非負性・再構成の精度のテスト。"""

    def test_shapes_and_nonnegativity(self):
        # W は m × k、H は k × n。乗法更新なので値は 0 以上のまま
        V = low_rank_matrix()
        W, H = nmf_factorize(V, 2, max_iter=50, seed=0)
        self.assertEqual(len(W), 3)
        self.assertTrue(all(len(row) == 2 for row in W))
        self.assertEqual(len(H), 2)
        self.assertTrue(all(len(row) == 4 for row in H))
        for row in W + H:
            for value in row:
                self.assertGreaterEqual(value, 0.0)

    def test_low_rank_matrix_is_reconstructed(self):
        # 真のランクと成分数が同じなら、反復を重ねると再構成誤差は小さくなる
        V = low_rank_matrix()
        W, H = nmf_factorize(V, 2, max_iter=2000, seed=1)
        self.assertLess(nmf_error(V, W, H), 1e-6)

    def test_same_seed_gives_same_result(self):
        # 同じ入力と seed なら、結果は完全に一致する（再現できる）
        V = low_rank_matrix()
        first = nmf_factorize(V, 2, max_iter=30, seed=7)
        second = nmf_factorize(V, 2, max_iter=30, seed=7)
        self.assertEqual(first, second)

    def test_error_decreases_monotonically(self):
        # 反復回数を 1, 2, ... と増やすと、同じ seed の誤差は減るか同じ（単調性）
        V = low_rank_matrix()
        errors = [nmf_error(V, *nmf_factorize(V, 2, max_iter=k, seed=3)) for k in range(1, 40)]
        for before, after in zip(errors, errors[1:]):
            self.assertLessEqual(after, before + 1e-12)

    def test_single_component_of_rank_one_matrix(self):
        # 行が同じ比の 1 ランク行列は、成分数 1 で正確に再構成できる
        V = [[1.0, 2.0, 3.0], [2.0, 4.0, 6.0]]
        W, H = nmf_factorize(V, 1, max_iter=1000, seed=0)
        self.assertLess(nmf_error(V, W, H), 1e-6)


class TestError(unittest.TestCase):
    """nmf_error が Frobenius ノルムを返すかのテスト。"""

    def test_zero_error_for_exact_factorization(self):
        # W H が V と完全に一致すれば誤差は 0
        V = [[2.0, 4.0], [1.0, 2.0]]
        W = [[1.0], [0.5]]
        H = [[2.0, 4.0]]
        self.assertAlmostEqual(nmf_error(V, W, H), 0.0)

    def test_error_is_frobenius_norm(self):
        # 誤差 [[1, 0], [0, 0]] の Frobenius ノルムは 1
        V = [[1.0, 0.0], [0.0, 0.0]]
        W = [[0.0], [0.0]]
        H = [[0.0, 0.0]]
        self.assertAlmostEqual(nmf_error(V, W, H), 1.0)
        # 誤差の 3 と 4 の二乗和の平方根は 5
        V2 = [[3.0, 0.0], [4.0, 0.0]]
        self.assertAlmostEqual(nmf_error(V2, W, H), 5.0)

    def test_shape_mismatch_raises(self):
        # W と H の形が V と合わなければ ValueError
        V = [[1.0, 2.0], [3.0, 4.0]]
        with self.assertRaises(ValueError):
            nmf_error(V, [[1.0]], [[1.0, 2.0]])


class TestValidation(unittest.TestCase):
    """不正な入力で ValueError・TypeError になるかのテスト。"""

    def test_negative_entry_raises(self):
        # 入力に負の値があれば ValueError
        with self.assertRaises(ValueError):
            nmf_factorize([[1.0, -0.5], [2.0, 3.0]], 1)

    def test_components_out_of_range_raise(self):
        # 成分数は 1 以上で、行列の次元 min(m, n) 以下
        V = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        with self.assertRaises(ValueError):
            nmf_factorize(V, 0)
        with self.assertRaises(ValueError):
            nmf_factorize(V, 3)

    def test_bool_components_raise_type_error(self):
        # bool は成分数として拒否する
        with self.assertRaises(TypeError):
            nmf_factorize([[1.0, 2.0]], True)

    def test_non_finite_entry_raises(self):
        # NaN・無限大の要素は ValueError
        with self.assertRaises(ValueError):
            nmf_factorize([[1.0, math.nan]], 1)
        with self.assertRaises(ValueError):
            nmf_factorize([[1.0, math.inf]], 1)

    def test_ragged_matrix_raises(self):
        # 行の長さが揃っていなければ ValueError
        with self.assertRaises(ValueError):
            nmf_factorize([[1.0, 2.0], [3.0]], 1)

    def test_empty_matrix_raises(self):
        # 空の行列は ValueError
        with self.assertRaises(ValueError):
            nmf_factorize([], 1)

    def test_non_numeric_entry_raises_type_error(self):
        # 数値でない要素は TypeError
        with self.assertRaises(TypeError):
            nmf_factorize([[1.0, "a"]], 1)

    def test_max_iter_must_be_positive(self):
        # 反復回数は 1 以上
        with self.assertRaises(ValueError):
            nmf_factorize([[1.0, 2.0]], 1, max_iter=0)


class TestAliases(unittest.TestCase):
    """日本語の別名が同じ関数を指すかのテスト。"""

    def test_japanese_names_are_same_functions(self):
        self.assertIs(日本語.非負値行列因子分解, nmf_factorize)
        self.assertIs(日本語.非負値行列因子分解_誤差, nmf_error)


if __name__ == "__main__":
    unittest.main()
