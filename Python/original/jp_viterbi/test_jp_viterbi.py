"""jp_viterbi の単体テスト（unittest）。

期待値は、設計書の規則（天気の例の手計算・同点の辞書順・確率 0 の扱い）から求めた値だけを書く。
"""

import math
import unittest

from jp_viterbi import log_viterbi, viterbi
import 日本語


def weather_tables():
    # 天気の例の隠れ状態（H・C）と、観測（アイスの個数 1〜3）の確率の表
    states = ["H", "C"]
    start_p = {"H": 0.6, "C": 0.4}
    trans_p = {"H": {"H": 0.7, "C": 0.3}, "C": {"H": 0.4, "C": 0.6}}
    emit_p = {"H": {1: 0.1, 2: 0.4, 3: 0.5}, "C": {1: 0.5, 2: 0.4, 3: 0.1}}
    return states, start_p, trans_p, emit_p


class TestWeatherExample(unittest.TestCase):
    """天気の例で、最尤の系列と確率が手計算と一致するかのテスト。"""

    def test_viterbi_returns_expected_path_and_log_probability(self):
        # 観測 [3, 1, 3] の最尤は H, C, H で、確率は 0.6*0.5*0.3*0.5*0.4*0.5 = 0.009
        states, start_p, trans_p, emit_p = weather_tables()
        path, log_prob = viterbi([3, 1, 3], states, start_p, trans_p, emit_p)
        self.assertEqual(path, ["H", "C", "H"])
        self.assertAlmostEqual(log_prob, math.log(0.009))

    def test_second_example_path_is_all_c(self):
        # 観測 [1, 1, 1] の最尤は C, C, C で、確率は 0.4*0.5*0.6*0.5*0.6*0.5 = 0.018
        states, start_p, trans_p, emit_p = weather_tables()
        path, log_prob = viterbi([1, 1, 1], states, start_p, trans_p, emit_p)
        self.assertEqual(path, ["C", "C", "C"])
        self.assertAlmostEqual(log_prob, math.log(0.018))

    def test_result_path_is_list_of_state_names(self):
        # 戻り値の経路は状態名の list
        states, start_p, trans_p, emit_p = weather_tables()
        path, log_prob = viterbi([2], states, start_p, trans_p, emit_p)
        self.assertIsInstance(path, list)
        self.assertEqual(path, ["H"])
        # 確率は 0.6 * 0.4 = 0.24 なので、対数を exp で戻すと一致する
        self.assertAlmostEqual(math.exp(log_prob), 0.24)


class TestLogMatchesProbability(unittest.TestCase):
    """対数版と通常版が同じ結果になることのテスト。"""

    def test_log_viterbi_matches_viterbi(self):
        # 同じ入力で、経路は一致し、対数の確率はほぼ一致する
        states, start_p, trans_p, emit_p = weather_tables()
        for observed in ([3, 1, 3], [1, 1, 1], [2], [1, 2, 3, 3]):
            with self.subTest(observed=observed):
                plain = viterbi(observed, states, start_p, trans_p, emit_p)
                logged = log_viterbi(observed, states, start_p, trans_p, emit_p)
                self.assertEqual(plain[0], logged[0])
                self.assertAlmostEqual(plain[1], logged[1])


class TestEmptyObservations(unittest.TestCase):
    """観測列が空のときの扱いのテスト。"""

    def test_viterbi_returns_empty_path_and_zero(self):
        # 観測が空なら ([], 0.0)
        states, start_p, trans_p, emit_p = weather_tables()
        self.assertEqual(viterbi([], states, start_p, trans_p, emit_p), ([], 0.0))

    def test_log_viterbi_returns_empty_path_and_zero(self):
        # 対数版も同じく ([], 0.0)
        states, start_p, trans_p, emit_p = weather_tables()
        self.assertEqual(log_viterbi([], states, start_p, trans_p, emit_p), ([], 0.0))

    def test_str_observation_is_sequence_of_characters(self):
        # 文字列は 1 文字ずつの観測として扱う
        states = ["A"]
        path, log_prob = viterbi("ab", states, {"A": 1.0}, {"A": {"A": 1.0}},
                                 {"A": {"a": 0.5, "b": 0.5}})
        self.assertEqual(path, ["A", "A"])
        self.assertAlmostEqual(log_prob, math.log(0.25))


class TestZeroProbability(unittest.TestCase):
    """確率 0 の経路を含めない扱いのテスト。"""

    def test_zero_start_state_is_excluded(self):
        # 開始確率 0 の状態 C は経路に現れない
        states = ["C", "H"]
        start_p = {"H": 1.0, "C": 0.0}
        trans_p = {"H": {"H": 1.0, "C": 0.0}, "C": {"H": 1.0, "C": 0.0}}
        emit_p = {"H": {"x": 0.5}, "C": {"x": 0.5}}
        path, log_prob = viterbi(["x", "x"], states, start_p, trans_p, emit_p)
        self.assertEqual(path, ["H", "H"])
        self.assertAlmostEqual(log_prob, math.log(0.25))

    def test_all_paths_zero_raises_value_error_in_both(self):
        # 全経路の確率が 0 なら、通常版も対数版も ValueError
        states = ["A", "B"]
        start_p = {"A": 0.0, "B": 0.0}
        trans_p = {"A": {"A": 1.0, "B": 1.0}, "B": {"A": 1.0, "B": 1.0}}
        emit_p = {"A": {"x": 1.0}, "B": {"x": 1.0}}
        with self.assertRaises(ValueError):
            viterbi(["x"], states, start_p, trans_p, emit_p)
        with self.assertRaises(ValueError):
            log_viterbi(["x"], states, start_p, trans_p, emit_p)


class TestTieBreaking(unittest.TestCase):
    """同点の経路を状態名の辞書順で先のものにするテスト。"""

    def test_single_observation_tie_prefers_smaller_name(self):
        # B と A が同じ確率なら、辞書順で先の A を採る
        states = ["B", "A"]
        start_p = {"A": 0.5, "B": 0.5}
        trans_p = {"A": {"A": 1.0, "B": 1.0}, "B": {"A": 1.0, "B": 1.0}}
        emit_p = {"A": {"x": 0.5}, "B": {"x": 0.5}}
        self.assertEqual(viterbi(["x"], states, start_p, trans_p, emit_p)[0], ["A"])
        self.assertEqual(log_viterbi(["x"], states, start_p, trans_p, emit_p)[0], ["A"])

    def test_full_tie_gives_lexicographically_first_path(self):
        # すべての経路が同点なら、A, A, A の辞書順で先の経路を採る
        states = ["B", "A"]
        start_p = {"A": 0.5, "B": 0.5}
        trans_p = {"A": {"A": 0.5, "B": 0.5}, "B": {"A": 0.5, "B": 0.5}}
        emit_p = {"A": {"x": 0.5}, "B": {"x": 0.5}}
        path, _ = viterbi(["x", "x"], states, start_p, trans_p, emit_p)
        self.assertEqual(path, ["A", "A"])


class TestUnderflow(unittest.TestCase):
    """長い観測列で、対数版だけが結果を返せることのテスト。"""

    def test_log_version_handles_long_sequence(self):
        # 400 個の観測では確率の積が 0 に落ちるため、通常版は ValueError
        # 対数版は 400 * log(0.05) を返す（各時刻の寄与は 0.5 * 0.1 = 0.05）
        states = ["A", "B"]
        start_p = {"A": 0.5, "B": 0.5}
        trans_p = {"A": {"A": 0.5, "B": 0.5}, "B": {"A": 0.5, "B": 0.5}}
        emit_p = {"A": {"x": 0.1}, "B": {"x": 0.1}}
        observed = ["x"] * 400
        with self.assertRaises(ValueError):
            viterbi(observed, states, start_p, trans_p, emit_p)
        path, log_prob = log_viterbi(observed, states, start_p, trans_p, emit_p)
        self.assertEqual(path, ["A"] * 400)
        self.assertAlmostEqual(log_prob, 400 * math.log(0.05))


class TestInvalidInput(unittest.TestCase):
    """引数の型と値の検査のテスト。"""

    def setUp(self):
        # 検査の基準になる正しい表
        self.states, self.start_p, self.trans_p, self.emit_p = weather_tables()

    def test_observations_wrong_type_raises_type_error(self):
        # 観測列は list・tuple・str のいずれかで、数値は TypeError
        with self.assertRaises(TypeError):
            viterbi(3, self.states, self.start_p, self.trans_p, self.emit_p)

    def test_states_not_str_raises_type_error(self):
        # 状態名が str でないと TypeError
        with self.assertRaises(TypeError):
            viterbi([1], [1, 2], self.start_p, self.trans_p, self.emit_p)

    def test_empty_or_duplicated_states_raise_value_error(self):
        # 状態が空、または重複していると ValueError
        with self.assertRaises(ValueError):
            viterbi([1], [], self.start_p, self.trans_p, self.emit_p)
        with self.assertRaises(ValueError):
            viterbi([1], ["H", "H"], self.start_p, self.trans_p, self.emit_p)

    def test_missing_observation_in_emit_raises_value_error(self):
        # emit_p に観測 4 が無ければ ValueError
        with self.assertRaises(ValueError):
            viterbi([3, 4], self.states, self.start_p, self.trans_p, self.emit_p)
        with self.assertRaises(ValueError):
            log_viterbi([3, 4], self.states, self.start_p, self.trans_p, self.emit_p)

    def test_missing_state_in_start_raises_value_error(self):
        # start_p に状態 C が無ければ ValueError
        with self.assertRaises(ValueError):
            viterbi([1], self.states, {"H": 0.6}, self.trans_p, self.emit_p)

    def test_missing_transition_raises_value_error(self):
        # trans_p の H から C への遷移が無ければ ValueError
        with self.assertRaises(ValueError):
            viterbi([1], self.states, self.start_p,
                    {"H": {"H": 0.7}, "C": {"H": 0.4, "C": 0.6}}, self.emit_p)

    def test_negative_or_nan_probability_raises_value_error(self):
        # 負の確率と NaN は ValueError
        bad_start = {"H": -0.1, "C": 0.4}
        with self.assertRaises(ValueError):
            viterbi([1], self.states, bad_start, self.trans_p, self.emit_p)
        bad_emit = {"H": {1: float("nan"), 2: 0.4, 3: 0.5}, "C": {1: 0.5, 2: 0.4, 3: 0.1}}
        with self.assertRaises(ValueError):
            log_viterbi([1], self.states, self.start_p, self.trans_p, bad_emit)

    def test_bool_probability_raises_type_error(self):
        # bool は確率として扱わず TypeError
        bad_start = {"H": True, "C": 0.4}
        with self.assertRaises(TypeError):
            viterbi([1], self.states, bad_start, self.trans_p, self.emit_p)

    def test_table_not_dict_raises_type_error(self):
        # 確率の表は dict のみ
        with self.assertRaises(TypeError):
            viterbi([1], self.states, [0.6, 0.4], self.trans_p, self.emit_p)

    def test_sum_not_one_is_accepted(self):
        # 確率の和が 1 でなくても例外にしない（正規化はしない）
        path, log_prob = viterbi([1], ["A"], {"A": 2.0}, {"A": {"A": 2.0}}, {"A": {1: 3.0}})
        self.assertEqual(path, ["A"])
        self.assertAlmostEqual(log_prob, math.log(6.0))


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 最尤系列 と 対数の最尤系列 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.最尤系列, viterbi)
        self.assertIs(日本語.対数の最尤系列, log_viterbi)


if __name__ == "__main__":
    unittest.main()
