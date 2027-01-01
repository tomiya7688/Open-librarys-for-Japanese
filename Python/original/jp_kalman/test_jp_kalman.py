"""jp_kalman の単体テスト（unittest）。

期待値は、設計書の規則と 1 ステップの手計算（予測と更新の式）から求めた値だけを書く。
"""

import unittest

from jp_kalman import kalman_filter
import 日本語


class TestHandComputedStep(unittest.TestCase):
    """1 ステップの手計算と一致するかのテスト。"""

    def test_single_step_matches_hand_computation(self):
        # a=1, h=1, q=1, r=1, x0=0, p0=1, 観測 2.0
        # 予測: x=0, p=1+1=2。ゲイン k=2/(2+1)=2/3。更新: x=0+2/3*2=4/3, p=1*2/(2+1)=2/3
        estimates, variances = kalman_filter([2.0], a=1, h=1, q=1, r=1, x0=0, p0=1)
        self.assertAlmostEqual(estimates[0], 4 / 3)
        self.assertAlmostEqual(variances[0], 2 / 3)

    def test_returns_two_lists_of_same_length(self):
        # 戻り値は推定値と分散の list（観測と同じ長さ）
        estimates, variances = kalman_filter([1.0, 2.0, 3.0])
        self.assertIsInstance(estimates, list)
        self.assertIsInstance(variances, list)
        self.assertEqual(len(estimates), 3)
        self.assertEqual(len(variances), 3)


class TestConvergence(unittest.TestCase):
    """定数の系列に対する収束のテスト。"""

    def test_constant_series_converges_to_constant(self):
        # 観測が全部 5.0 なら、十分後の推定値は 5.0 に近づく
        estimates, _ = kalman_filter([5.0] * 60, a=1, h=1, q=0.01, r=1.0, x0=0.0, p0=1.0)
        self.assertAlmostEqual(estimates[-1], 5.0, delta=0.01)

    def test_variance_decreases_on_constant_series(self):
        # 観測が続くと、推定分散は減っていく（不確かさが小さくなる）
        _, variances = kalman_filter([5.0] * 20, q=0.01, r=1.0)
        self.assertLess(variances[-1], variances[0])


class TestMissingObservations(unittest.TestCase):
    """欠損（None）を含む系列のテスト。"""

    def test_none_does_not_raise(self):
        # 欠損を含んでも例外にならず、長さは観測と同じ
        estimates, variances = kalman_filter([1.0, None, 3.0, None, 5.0])
        self.assertEqual(len(estimates), 5)
        self.assertEqual(len(variances), 5)

    def test_none_step_grows_variance(self):
        # 欠損の時刻は予測のみなので、分散は前の時刻より大きくなる
        _, variances = kalman_filter([1.0, None, 3.0], a=1, h=1, q=1, r=1, p0=1)
        # 時刻 0 の更新後の分散 2/3 に q=1 を足した値が、欠損時刻の分散
        self.assertAlmostEqual(variances[1], 2 / 3 + 1)
        self.assertGreater(variances[1], variances[0])

    def test_none_step_keeps_prediction_estimate(self):
        # 欠損の時刻の推定値は、a * x の予測そのもの（a=2 なら 2 倍）
        estimates, _ = kalman_filter([None], a=2, x0=3.0)
        self.assertAlmostEqual(estimates[0], 6.0)


class TestVarianceIsPositive(unittest.TestCase):
    """推定分散が正であることのテスト。"""

    def test_all_variances_positive(self):
        # 観測と欠損が混ざっても、全ての推定分散は 0 より大きい
        _, variances = kalman_filter([1.0, None, -2.0, 0.5, None, 4.0], q=0.1, r=0.5, p0=0.01)
        for v in variances:
            self.assertGreater(v, 0)

    def test_variances_positive_for_extreme_noise_ratio(self):
        # 観測雑音が非常に小さくても、分散は正のまま
        _, variances = kalman_filter([1.0, 2.0, 3.0], q=1e-6, r=1e-9)
        for v in variances:
            self.assertGreater(v, 0)


class TestTimeVaryingParameters(unittest.TestCase):
    """時刻ごとの列を渡す（定常ではない系）のテスト。"""

    def test_sequence_r_matches_scalar_when_equal(self):
        # 全時刻で同じ値の列は、スカラーと同じ結果になる
        obs = [1.0, 2.0, 3.0]
        scalar = kalman_filter(obs, r=2.0)
        sequence = kalman_filter(obs, r=[2.0, 2.0, 2.0])
        self.assertEqual(scalar, sequence)

    def test_sequence_r_uses_each_step_value(self):
        # 時刻 0 の r=1 と、時刻 1 の r=100 で結果が違う（列の値が使われている）
        obs = [2.0, 2.0]
        est_a, _ = kalman_filter(obs, r=[1.0, 1.0])
        est_b, _ = kalman_filter(obs, r=[1.0, 100.0])
        self.assertNotAlmostEqual(est_a[1], est_b[1])

    def test_sequence_length_mismatch_raises_value_error(self):
        # 列の長さが観測と違うと ValueError
        with self.assertRaises(ValueError):
            kalman_filter([1.0, 2.0, 3.0], q=[1.0, 1.0])


class TestEmptyObservations(unittest.TestCase):
    """観測列が空のときのテスト。"""

    def test_empty_returns_empty_lists(self):
        # 空の観測列は、空の推定値と空の分散を返す
        self.assertEqual(kalman_filter([]), ([], []))


class TestInvalidInput(unittest.TestCase):
    """不正な引数の例外のテスト。"""

    def test_q_must_be_positive(self):
        with self.assertRaises(ValueError):
            kalman_filter([1.0], q=0)
        with self.assertRaises(ValueError):
            kalman_filter([1.0], q=-1.0)

    def test_r_must_be_positive(self):
        with self.assertRaises(ValueError):
            kalman_filter([1.0], r=0.0)

    def test_p0_must_be_positive(self):
        with self.assertRaises(ValueError):
            kalman_filter([1.0], p0=0)

    def test_nan_observation_raises_value_error(self):
        with self.assertRaises(ValueError):
            kalman_filter([float("nan")])

    def test_infinite_parameter_raises_value_error(self):
        with self.assertRaises(ValueError):
            kalman_filter([1.0], a=float("inf"))

    def test_bool_parameter_raises_type_error(self):
        # フラグを数値として渡した誤りを防ぐため、bool は拒否する
        with self.assertRaises(TypeError):
            kalman_filter([1.0], q=True)

    def test_bool_observation_raises_type_error(self):
        with self.assertRaises(TypeError):
            kalman_filter([True])

    def test_string_observation_raises_type_error(self):
        with self.assertRaises(TypeError):
            kalman_filter([1.0, "2"])

    def test_observations_must_be_list_or_tuple(self):
        with self.assertRaises(TypeError):
            kalman_filter(1.0)


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名が同じ関数を指すことのテスト。"""

    def test_alias_is_same_function(self):
        self.assertIs(日本語.カルマンフィルタ, kalman_filter)

    def test_alias_gives_same_result(self):
        self.assertEqual(日本語.カルマンフィルタ([1.0, 2.0]), kalman_filter([1.0, 2.0]))


if __name__ == "__main__":
    unittest.main()
