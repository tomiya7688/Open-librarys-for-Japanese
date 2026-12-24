"""jp_isolation_forest の単体テスト（unittest）。

期待値は、設計書の規則（c(n) の式・経路長の正規化・同じ点の扱い）から手計算した値と、固定された例での大小関係だけを書く。
"""

import math
import random
import unittest

import jp_isolation_forest as jif
from jp_isolation_forest import IsolationForest, _c, anomaly_scores
import 日本語


def _cluster_with_outlier():
    # 固定の seed で作った 50 点の正規分布の塊と、その外側の 1 点（最後の点）
    rng = random.Random(1)
    points = [[rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(50)]
    points.append([12.0, -9.0])
    return points


class TestOutlierScore(unittest.TestCase):
    """外れた点のスコアが高くなることのテスト。"""

    def test_outlier_has_highest_score(self):
        # 塊から外れた最後の点が、最も高いスコアになる
        points = _cluster_with_outlier()
        scores = anomaly_scores(points)
        self.assertEqual(max(range(len(scores)), key=lambda i: scores[i]), len(points) - 1)

    def test_outlier_score_exceeds_cluster_scores(self):
        # 外れ値のスコアは、塊の点の最大スコアより高い
        scores = anomaly_scores(_cluster_with_outlier())
        self.assertGreater(scores[-1], max(scores[:-1]))

    def test_scores_are_in_range(self):
        # スコアは 0 より大きく 1 以下になる
        for score in anomaly_scores(_cluster_with_outlier()):
            self.assertGreater(score, 0.0)
            self.assertLessEqual(score, 1.0)


class TestDeterminism(unittest.TestCase):
    """同じ seed では同じ結果になることのテスト。"""

    def test_same_seed_gives_same_scores(self):
        # 同じ引数で 2 回計算すると、結果は完全に一致する
        points = _cluster_with_outlier()
        self.assertEqual(anomaly_scores(points, seed=7), anomaly_scores(points, seed=7))

    def test_fit_twice_gives_same_scores(self):
        # 同じ seed の森を作り直しても、同じスコアになる
        points = _cluster_with_outlier()
        first = IsolationForest(seed=3).fit(points).score(points)
        second = IsolationForest(seed=3).fit(points).score(points)
        self.assertEqual(first, second)


class TestExactValues(unittest.TestCase):
    """手計算できる値のテスト。"""

    def test_c_values(self):
        # c(1) = 0、c(2) = 2H(1) - 2*1/2 = 1、c(3) = 2H(2) - 2*2/3 = 5/3
        self.assertEqual(_c(1), 0.0)
        self.assertAlmostEqual(_c(2), 1.0)
        self.assertAlmostEqual(_c(3), 5.0 / 3.0)

    def test_two_points_always_score_half(self):
        # 点が 2 つ（部分標本数 2）なら、木の深さは 1 で、経路長の平均は c(2) = 1 になる。
        # スコアは 2^(-1/1) = 0.5 になる（点が同じでも別でも同じ）
        self.assertEqual(anomaly_scores([[0, 0], [1, 1]], n_trees=5, sample_size=2, seed=0), [0.5, 0.5])

    def test_identical_points_score_half(self):
        # 全ての点が同じなら分割できず、経路長は c(n) になるので、スコアは 0.5 になる
        self.assertEqual(anomaly_scores([[1, 1]] * 4, n_trees=10, sample_size=4, seed=0), [0.5] * 4)

    def test_single_point_scores_half(self):
        # 点が 1 つだけの学習では c(1) = 0 なので、中立の 0.5 にする
        self.assertEqual(anomaly_scores([[3.0]]), [0.5])


class TestPointsAndSampleSize(unittest.TestCase):
    """点数と部分標本数の扱いのテスト。"""

    def test_sample_size_larger_than_points_is_truncated(self):
        # sample_size が点数より大きくても、点数を部分標本数として動き、点の数だけ結果が返る
        scores = anomaly_scores([[1.0], [2.0], [3.0]], sample_size=100)
        self.assertEqual(len(scores), 3)

    def test_empty_points_return_empty_list(self):
        # 空の点群は空の list を返す
        self.assertEqual(anomaly_scores([]), [])

    def test_tuple_points_are_accepted(self):
        # 点が tuple でも list と同じ結果になる
        points = _cluster_with_outlier()
        as_tuples = tuple(tuple(p) for p in points)
        self.assertEqual(anomaly_scores(as_tuples, seed=2), anomaly_scores(points, seed=2))

    def test_fit_empty_raises_value_error(self):
        # 学習に空の点群は使えないので ValueError
        with self.assertRaises(ValueError):
            IsolationForest().fit([])

    def test_score_before_fit_raises_runtime_error(self):
        # fit の前の score は RuntimeError
        with self.assertRaises(RuntimeError):
            IsolationForest().score([[1.0]])


class TestValidation(unittest.TestCase):
    """引数と点群の検査のテスト。"""

    def test_sample_size_below_two_raises_value_error(self):
        # sample_size は 2 以上
        with self.assertRaises(ValueError):
            IsolationForest(sample_size=1)

    def test_sample_size_bool_raises_type_error(self):
        # bool は数値として受け付けない
        with self.assertRaises(TypeError):
            IsolationForest(sample_size=True)

    def test_sample_size_float_raises_type_error(self):
        # 2.0 のような float も int ではないので TypeError
        with self.assertRaises(TypeError):
            anomaly_scores([[1.0], [2.0]], sample_size=2.0)

    def test_n_trees_below_one_raises_value_error(self):
        # n_trees は 1 以上
        with self.assertRaises(ValueError):
            anomaly_scores([[1.0], [2.0]], n_trees=0)

    def test_n_trees_bool_raises_type_error(self):
        # bool は n_trees にも使えない
        with self.assertRaises(TypeError):
            anomaly_scores([[1.0], [2.0]], n_trees=False)

    def test_seed_bool_raises_type_error(self):
        # bool は seed にも使えない
        with self.assertRaises(TypeError):
            IsolationForest(seed=True)

    def test_dimension_mismatch_in_points_raises_value_error(self):
        # 点ごとに次元が違うと ValueError
        with self.assertRaises(ValueError):
            anomaly_scores([[1.0, 2.0], [3.0]])

    def test_score_dimension_mismatch_raises_value_error(self):
        # fit と score で次元が違うと ValueError
        forest = IsolationForest().fit([[1.0, 2.0], [3.0, 4.0]])
        with self.assertRaises(ValueError):
            forest.score([[1.0]])

    def test_nan_raises_value_error(self):
        # NaN は ValueError
        with self.assertRaises(ValueError):
            anomaly_scores([[1.0], [float("nan")]])

    def test_infinity_raises_value_error(self):
        # 無限大は ValueError
        with self.assertRaises(ValueError):
            anomaly_scores([[1.0], [math.inf]])

    def test_bool_coordinate_raises_type_error(self):
        # 座標に bool を入れると TypeError
        with self.assertRaises(TypeError):
            anomaly_scores([[True], [2.0]])

    def test_points_must_be_list_or_tuple(self):
        # 点群が str のときは TypeError
        with self.assertRaises(TypeError):
            anomaly_scores("abc")


class TestPackageExports(unittest.TestCase):
    """公開名と日本語の別名のテスト。"""

    def test_package_exports_names(self):
        # 英語名がモジュールから参照できる
        self.assertIs(jif.IsolationForest, IsolationForest)
        self.assertIs(jif.anomaly_scores, anomaly_scores)

    def test_japanese_aliases_share_objects(self):
        # 日本語の別名は、英語名と同じオブジェクトを指す
        self.assertIs(日本語.孤立化森, IsolationForest)
        self.assertIs(日本語.異常スコア, anomaly_scores)


if __name__ == "__main__":
    unittest.main()
