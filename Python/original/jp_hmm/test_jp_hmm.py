"""jp_hmm の単体テスト（unittest）。

期待値は、設計書の規則（1 状態の解析解・全経路の総和による尤度・事後確率の和）から求めた値だけを書く。
"""

import itertools
import math
import unittest

from jp_hmm import hmm_backward, hmm_forward, hmm_posterior
import 日本語


def weather_tables():
    # 天気の例の隠れ状態（H・C）と、観測（アイスの個数 1〜3）の確率の表
    states = ["H", "C"]
    start_p = {"H": 0.6, "C": 0.4}
    trans_p = {"H": {"H": 0.7, "C": 0.3}, "C": {"H": 0.4, "C": 0.6}}
    emit_p = {"H": {1: 0.1, 2: 0.4, 3: 0.5}, "C": {1: 0.5, 2: 0.4, 3: 0.1}}
    return states, start_p, trans_p, emit_p


def brute_force_likelihood(observed, states, start_p, trans_p, emit_p):
    # 全ての状態系列の確率を足し合わせ、観測列の尤度を直接求める（検算用）
    total = 0.0
    for path in itertools.product(states, repeat=len(observed)):
        p = start_p[path[0]] * emit_p[path[0]][observed[0]]
        for t in range(1, len(observed)):
            p *= trans_p[path[t - 1]][path[t]] * emit_p[path[t]][observed[t]]
        total += p
    return total


def brute_force_posterior(observed, states, start_p, trans_p, emit_p):
    # 時刻 t で状態 i にいる系列の確率を、全体の尤度で割って事後確率を求める（検算用）
    likelihood = brute_force_likelihood(observed, states, start_p, trans_p, emit_p)
    result = [{s: 0.0 for s in states} for _ in observed]
    for path in itertools.product(states, repeat=len(observed)):
        p = start_p[path[0]] * emit_p[path[0]][observed[0]]
        for t in range(1, len(observed)):
            p *= trans_p[path[t - 1]][path[t]] * emit_p[path[t]][observed[t]]
        for t, s in enumerate(path):
            result[t][s] += p / likelihood
    return result


class TestOneStateAnalytic(unittest.TestCase):
    """1 状態のモデルは、観測の独立な積と一致するかのテスト。"""

    def test_forward_equals_sum_of_log_emissions(self):
        # 1 状態なら尤度は出力確率の積そのもの: log(0.2 * 0.5 * 0.3)
        states = ["S"]
        start_p = {"S": 1.0}
        trans_p = {"S": {"S": 1.0}}
        emit_p = {"S": {"a": 0.2, "b": 0.5, "c": 0.3}}
        ll = hmm_forward(["a", "b", "c"], states, start_p, trans_p, emit_p)
        self.assertAlmostEqual(ll, math.log(0.2) + math.log(0.5) + math.log(0.3))

    def test_posterior_is_one_at_each_time(self):
        # 1 状態の事後確率は、どの時刻も 1.0
        states = ["S"]
        start_p = {"S": 1.0}
        trans_p = {"S": {"S": 1.0}}
        emit_p = {"S": {"a": 0.2, "b": 0.5}}
        post = hmm_posterior(["a", "b"], states, start_p, trans_p, emit_p)
        self.assertEqual(len(post), 2)
        for row in post:
            self.assertAlmostEqual(row["S"], 1.0)


class TestWeatherExample(unittest.TestCase):
    """天気の例で、全経路の総和による尤度と事後確率が一致するかのテスト。"""

    def test_forward_matches_brute_force_likelihood(self):
        # 観測 [3, 1, 3] の尤度は、全 8 経路の確率の和と一致する
        states, start_p, trans_p, emit_p = weather_tables()
        observed = [3, 1, 3]
        expected = math.log(brute_force_likelihood(observed, states, start_p, trans_p, emit_p))
        self.assertAlmostEqual(hmm_forward(observed, states, start_p, trans_p, emit_p), expected)

    def test_forward_of_single_observation(self):
        # 観測 [1] だけなら尤度は 0.6*0.1 + 0.4*0.5 = 0.26
        states, start_p, trans_p, emit_p = weather_tables()
        ll = hmm_forward([1], states, start_p, trans_p, emit_p)
        self.assertAlmostEqual(ll, math.log(0.26))

    def test_posterior_matches_brute_force(self):
        # 事後確率は全経路から直接求めた値と一致する
        states, start_p, trans_p, emit_p = weather_tables()
        observed = [3, 1, 3]
        expected = brute_force_posterior(observed, states, start_p, trans_p, emit_p)
        actual = hmm_posterior(observed, states, start_p, trans_p, emit_p)
        for t in range(len(observed)):
            for s in states:
                self.assertAlmostEqual(actual[t][s], expected[t][s])

    def test_posterior_each_time_sums_to_one(self):
        # 各時刻の事後確率の和は 1
        states, start_p, trans_p, emit_p = weather_tables()
        post = hmm_posterior([3, 1, 3, 2, 2], states, start_p, trans_p, emit_p)
        for row in post:
            self.assertAlmostEqual(sum(row.values()), 1.0)

    def test_backward_last_time_is_one_and_scales_match_forward(self):
        # 最後の時刻の後ろ向き変数は 1。時刻 0 の前向き（和で正規化）と後ろ向きの積の和は 1 になる
        states, start_p, trans_p, emit_p = weather_tables()
        observed = [3, 1, 3]
        betas = hmm_backward(observed, states, start_p, trans_p, emit_p)
        self.assertEqual(len(betas), 3)
        self.assertAlmostEqual(betas[2]["H"], 1.0)
        self.assertAlmostEqual(betas[2]["C"], 1.0)
        # α̂_0(i) = π_i b_i(o_0) / c_0 と β̂_0 の内積は、尺度が揃っていれば 1 になる
        raw = {s: start_p[s] * emit_p[s][observed[0]] for s in states}
        c0 = sum(raw.values())
        inner = sum((raw[s] / c0) * betas[0][s] for s in states)
        self.assertAlmostEqual(inner, 1.0)


class TestValidation(unittest.TestCase):
    """不正な入力で ValueError・TypeError になるかのテスト。"""

    def setUp(self):
        self.states, self.start_p, self.trans_p, self.emit_p = weather_tables()

    def test_empty_observations_raise_value_error(self):
        # 観測が空のときは ValueError
        with self.assertRaises(ValueError):
            hmm_forward([], self.states, self.start_p, self.trans_p, self.emit_p)
        with self.assertRaises(ValueError):
            hmm_posterior([], self.states, self.start_p, self.trans_p, self.emit_p)

    def test_transition_row_not_summing_to_one_raises(self):
        # 遷移行列の行和が 1 でなければ ValueError
        bad = {"H": {"H": 0.7, "C": 0.7}, "C": {"H": 0.4, "C": 0.6}}
        with self.assertRaises(ValueError):
            hmm_forward([1, 2], self.states, self.start_p, bad, self.emit_p)

    def test_initial_distribution_not_summing_to_one_raises(self):
        # 初期分布の和が 1 でなければ ValueError
        bad = {"H": 0.6, "C": 0.6}
        with self.assertRaises(ValueError):
            hmm_backward([1, 2], self.states, bad, self.trans_p, self.emit_p)

    def test_negative_probability_raises(self):
        # 負の確率は ValueError
        bad = {"H": {"H": 1.2, "C": -0.2}, "C": {"H": 0.4, "C": 0.6}}
        with self.assertRaises(ValueError):
            hmm_posterior([1], self.states, self.start_p, bad, self.emit_p)

    def test_bool_probability_raises_type_error(self):
        # bool は確率として拒否する
        bad = {"H": True, "C": 0.4}
        with self.assertRaises(TypeError):
            hmm_forward([1], self.states, bad, self.trans_p, self.emit_p)

    def test_missing_emission_symbol_raises(self):
        # 観測に現れる記号の出力確率が無ければ ValueError
        with self.assertRaises(ValueError):
            hmm_forward([9], self.states, self.start_p, self.trans_p, self.emit_p)

    def test_impossible_observation_raises(self):
        # どの状態からも出ない観測（確率 0）の尤度は定義されないので ValueError
        emit = {"H": {1: 0.0}, "C": {1: 0.0}}
        with self.assertRaises(ValueError):
            hmm_forward([1], self.states, self.start_p, self.trans_p, emit)

    def test_duplicate_states_raise(self):
        # 同じ名前の状態が重複していれば ValueError
        with self.assertRaises(ValueError):
            hmm_forward([1], ["H", "H"], self.start_p, self.trans_p, self.emit_p)


class TestAliases(unittest.TestCase):
    """日本語の別名が同じ関数を指すかのテスト。"""

    def test_japanese_names_are_same_functions(self):
        self.assertIs(日本語.隠れマルコフ_前向き, hmm_forward)
        self.assertIs(日本語.隠れマルコフ_後ろ向き, hmm_backward)
        self.assertIs(日本語.隠れマルコフ_事後確率, hmm_posterior)


if __name__ == "__main__":
    unittest.main()
