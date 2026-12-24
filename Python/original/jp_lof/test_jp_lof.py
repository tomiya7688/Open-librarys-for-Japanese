"""jp_lof の単体テスト（unittest）。

期待値は、設計書の規則（k 距離・到達可能距離・局所密度・LOF の式）から手計算した値だけを書く。
"""

import math
import unittest

from jp_lof import _check_k, _k_neighborhood, local_outlier_factor, outlier_indices
import 日本語


class TestExactValues(unittest.TestCase):
    """一直線上の点で、手計算の LOF と一致することのテスト。"""

    def test_collinear_points_exact_lof(self):
        # 点は 0, 1, 2, 10。k=1 のとき、点 0・1・2 の LOF は 1、点 10 は 8 になる
        # （点 10 の到達可能距離は max(k 距離 1, 距離 8) = 8 で、局所密度は 1/8）
        scores = local_outlier_factor([[0], [1], [2], [10]], k=1)
        expected = [1.0, 1.0, 1.0, 8.0]
        for got, want in zip(scores, expected):
            self.assertAlmostEqual(got, want)

    def test_outlier_is_far_point(self):
        # 離れた点 10 の LOF が 1.5 を超え、outlier_indices にその番号が入る
        points = [[0], [1], [2], [10]]
        self.assertEqual(outlier_indices(points, k=1, threshold=1.5), [3])

    def test_outlier_with_default_k_is_largest(self):
        # 既定の k=5 でも、離れた点の LOF が最大になる
        points = [[0], [1], [2], [3], [4], [5], [6], [100]]
        scores = local_outlier_factor(points)
        self.assertEqual(scores.index(max(scores)), 7)
        self.assertGreater(scores[7], 1.5)


class TestIdenticalPoints(unittest.TestCase):
    """同じ位置の点が並ぶときの有限性のテスト。"""

    def test_identical_points_give_finite_scores(self):
        # 同じ位置の点が 3 つあっても、全ての LOF は有限の値になる
        points = [[0, 0], [0, 0], [0, 0], [1, 1]]
        scores = local_outlier_factor(points, k=2)
        for score in scores:
            self.assertTrue(math.isfinite(score))

    def test_identical_points_have_lof_one(self):
        # 同じ位置の点同士は、局所密度が等しいので LOF は 1.0
        points = [[0, 0], [0, 0], [0, 0], [1, 1]]
        scores = local_outlier_factor(points, k=2)
        self.assertAlmostEqual(scores[0], 1.0)
        self.assertAlmostEqual(scores[1], 1.0)
        self.assertAlmostEqual(scores[2], 1.0)

    def test_separated_point_is_outlier_among_duplicates(self):
        # 同じ位置の点から離れた点は、閾値を超える外れ値になる
        points = [[0, 0], [0, 0], [0, 0], [1, 1]]
        self.assertEqual(outlier_indices(points, k=2, threshold=1.5), [3])


class TestNeighborhood(unittest.TestCase):
    """k 近傍（同距離の点を含む）と k 距離のテスト。"""

    def test_ties_at_kth_distance_are_included(self):
        # 点 0 から点 1 と点 2 が同じ距離 1 にある。k=1 でも両方を近傍に含める
        row = [0.0, 1.0, 1.0]
        kdist, neighbors = _k_neighborhood(row, 0, 1)
        self.assertEqual(kdist, 1.0)
        self.assertEqual(neighbors, [1, 2])

    def test_neighborhood_excludes_self(self):
        # 自分自身（距離 0）は近傍に含めない
        row = [0.0, 2.0, 5.0]
        kdist, neighbors = _k_neighborhood(row, 0, 2)
        self.assertEqual(kdist, 5.0)
        self.assertEqual(neighbors, [1, 2])


class TestKRange(unittest.TestCase):
    """k の範囲外が ValueError になることのテスト。"""

    def test_k_zero_raises_value_error(self):
        # k は 1 以上。0 は ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([[0], [1], [2]], k=0)

    def test_k_equal_to_point_count_raises_value_error(self):
        # k は点の数より小さい必要がある。等しい場合は ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([[0], [1], [2]], k=3)

    def test_empty_points_raises_value_error(self):
        # 点が無いと k の範囲を満たせないため ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([], k=1)

    def test_check_k_accepts_boundary(self):
        # 境界値 1 と 点の数 - 1 は有効
        _check_k(1, 2)
        _check_k(1, 3)
        _check_k(2, 3)


class TestDimensionAndNan(unittest.TestCase):
    """次元の不一致と NaN が ValueError になることのテスト。"""

    def test_dimension_mismatch_raises_value_error(self):
        # 次元が揃わない点の列は ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([[0, 0], [1], [2, 2]], k=1)

    def test_nan_coordinate_raises_value_error(self):
        # NaN を含む点は ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([[0.0], [float("nan")], [2.0]], k=1)

    def test_infinite_coordinate_raises_value_error(self):
        # 無限大を含む点は距離が壊れるため ValueError
        with self.assertRaises(ValueError):
            local_outlier_factor([[0.0], [float("inf")], [2.0]], k=1)

    def test_nan_threshold_raises_value_error(self):
        # threshold が NaN は比較できないため ValueError
        with self.assertRaises(ValueError):
            outlier_indices([[0], [1], [2]], k=1, threshold=float("nan"))


class TestTypeErrors(unittest.TestCase):
    """型が仕様と違うときに TypeError になることのテスト。"""

    def test_bool_k_raises_type_error(self):
        # bool は int として扱わず TypeError
        with self.assertRaises(TypeError):
            local_outlier_factor([[0], [1], [2]], k=True)

    def test_non_int_k_raises_type_error(self):
        # 文字列の k は TypeError
        with self.assertRaises(TypeError):
            local_outlier_factor([[0], [1], [2]], k="1")

    def test_bool_coordinate_raises_type_error(self):
        # 座標の bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            local_outlier_factor([[True], [1], [2]], k=1)

    def test_points_not_list_raises_type_error(self):
        # 点の列が str など list と tuple 以外なら TypeError
        with self.assertRaises(TypeError):
            local_outlier_factor("012", k=1)

    def test_point_not_sequence_raises_type_error(self):
        # 点そのものが数値なら TypeError
        with self.assertRaises(TypeError):
            local_outlier_factor([0, 1, 2], k=1)

    def test_bool_threshold_raises_type_error(self):
        # threshold に bool を渡すと TypeError
        with self.assertRaises(TypeError):
            outlier_indices([[0], [1], [2]], k=1, threshold=True)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 局所外れ値因子 と 外れ値の番号 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.局所外れ値因子, local_outlier_factor)
        self.assertIs(日本語.外れ値の番号, outlier_indices)


if __name__ == "__main__":
    unittest.main()
