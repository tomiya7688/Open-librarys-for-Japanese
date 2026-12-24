"""jp_dtw の単体テスト（unittest）。

期待値は、設計書の規則（局所距離・帯の制約・同点の順）から手計算した値だけを書く。
"""

import unittest

from jp_dtw import dtw_distance, dtw_path
import 日本語


class TestZeroDistance(unittest.TestCase):
    """距離が 0 になる場合のテスト。"""

    def test_same_series_has_zero_distance(self):
        # 同じ列の距離は 0 になる
        self.assertEqual(dtw_distance([1, 2, 3], [1, 2, 3]), 0.0)

    def test_repeated_elements_have_zero_distance(self):
        # 要素を繰り返して伸ばした列も、同じ列として対応できるので 0 になる
        self.assertEqual(dtw_distance([1, 2, 3], [1, 2, 2, 3]), 0.0)
        self.assertEqual(dtw_distance([1, 2, 3], [1, 1, 2, 2, 3, 3]), 0.0)


class TestExactValues(unittest.TestCase):
    """手計算した距離の値のテスト。"""

    def test_single_elements(self):
        # |1 - 3| = 2
        self.assertEqual(dtw_distance([1], [3]), 2.0)

    def test_different_lengths(self):
        # [1, 3] と [2] では、1 と 3 がどちらも 2 に対応する。|1-2| + |3-2| = 2
        self.assertEqual(dtw_distance([1, 3], [2]), 2.0)

    def test_equal_length_series(self):
        # 対角のみで対応する。|0-1| + |0-1| = 2
        self.assertEqual(dtw_distance([0, 0], [1, 1]), 2.0)

    def test_distance_is_float(self):
        # 戻り値は整数の入力でも float になる
        self.assertIsInstance(dtw_distance([1, 2], [1, 2]), float)


class TestWindow(unittest.TestCase):
    """帯の制約（window）のテスト。"""

    def test_window_zero_restricts_to_diagonal(self):
        # 対角だけなら |0-0| + |1-0| + |0-1| + |0-0| = 2
        self.assertEqual(dtw_distance([0, 1, 0, 0], [0, 0, 1, 0], window=0), 2.0)

    def test_window_one_allows_shift(self):
        # 幅 1 なら、ずれた対応 (0,1), (1,2), (2,3) が使えるので距離は 0
        self.assertEqual(dtw_distance([0, 1, 0, 0], [0, 0, 1, 0], window=1), 0.0)

    def test_window_none_is_unconstrained(self):
        # None と十分大きい window は同じ結果になる
        self.assertEqual(
            dtw_distance([0, 1, 0, 0], [0, 0, 1, 0]),
            dtw_distance([0, 1, 0, 0], [0, 0, 1, 0], window=10),
        )

    def test_small_window_is_widened_to_length_difference(self):
        # 長さの差 1 より小さい window 0 は 1 まで広げられ、終点に届く。
        # [1, 2, 3] と [1, 2, 3, 3] は 0 になる
        self.assertEqual(dtw_distance([1, 2, 3], [1, 2, 3, 3], window=0), 0.0)


class TestPath(unittest.TestCase):
    """対応経路（dtw_path）のテスト。"""

    def test_path_for_different_lengths(self):
        # 距離は 2.0、経路は (0,0), (1,0) の順
        self.assertEqual(dtw_path([1, 3], [2]), (2.0, [(0, 0), (1, 0)]))

    def test_identical_series_use_diagonal(self):
        # 同点のとき対角を優先するので、経路は対角になる
        self.assertEqual(
            dtw_path([1, 2, 3], [1, 2, 3]),
            (0.0, [(0, 0), (1, 1), (2, 2)]),
        )

    def test_tie_prefers_diagonal_then_up_then_left(self):
        # すべての組の距離が 0 なので、終点から対角を優先して戻る。
        # 経路は (0,0), (0,1), (1,2) になる
        self.assertEqual(
            dtw_path([0, 0], [0, 0, 0]),
            (0.0, [(0, 0), (0, 1), (1, 2)]),
        )

    def test_path_starts_and_ends_at_corners(self):
        # 経路は (0, 0) から (n-1, m-1) まで続く
        _, path = dtw_path([1, 5, 2], [1, 2, 2, 5])
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 3))

    def test_path_is_monotone_and_cost_matches_distance(self):
        # 各組は前の組から 0 か 1 ずつ増え、局所距離の和は distance と一致する
        a = [1, 4, 2, 8, 3]
        b = [1, 2, 4, 4, 7, 3]
        distance, path = dtw_path(a, b)
        for (i0, j0), (i1, j1) in zip(path, path[1:]):
            self.assertIn(i1 - i0, (0, 1))
            self.assertIn(j1 - j0, (0, 1))
            self.assertTrue((i1 - i0) + (j1 - j0) >= 1)
        total = sum(abs(a[i] - b[j]) for i, j in path)
        self.assertAlmostEqual(total, distance)
        self.assertEqual(distance, dtw_distance(a, b))

    def test_path_distance_equals_dtw_distance_with_window(self):
        # window を付けても、経路の距離は dtw_distance と一致する
        a = [0, 1, 0, 0]
        b = [0, 0, 1, 0]
        distance, path = dtw_path(a, b, window=0)
        self.assertEqual(distance, dtw_distance(a, b, window=0))
        for i, j in path:
            self.assertEqual(abs(i - j), 0)


class TestTupleInput(unittest.TestCase):
    """tuple の入力のテスト。"""

    def test_tuple_inputs_are_accepted(self):
        # list と tuple は同じ結果になる
        self.assertEqual(dtw_distance((1, 2, 3), (1, 2, 2, 3)), 0.0)
        self.assertEqual(dtw_path((1, 3), (2,)), dtw_path([1, 3], [2]))


class TestEmptySeries(unittest.TestCase):
    """空の列のテスト。"""

    def test_empty_first_series_raises_value_error(self):
        with self.assertRaises(ValueError):
            dtw_distance([], [1])

    def test_empty_second_series_raises_value_error(self):
        with self.assertRaises(ValueError):
            dtw_path([1], ())


class TestInvalidValues(unittest.TestCase):
    """不正な要素の扱いのテスト。"""

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            dtw_distance([1.0, float("nan")], [1.0])

    def test_infinity_raises_value_error(self):
        with self.assertRaises(ValueError):
            dtw_distance([1.0], [float("inf")])
        with self.assertRaises(ValueError):
            dtw_path([float("-inf")], [1.0])

    def test_huge_int_raises_value_error(self):
        # float にできない大きな int は有限な数として扱えない
        with self.assertRaises(ValueError):
            dtw_distance([10 ** 400], [1])

    def test_distance_overflow_raises_value_error(self):
        # 入力は有限でも、差が float の範囲を超えるなら距離は有限にならない
        with self.assertRaises(ValueError):
            dtw_distance([1e308, 0.0], [-1e308, 0.0])


class TestTypeError(unittest.TestCase):
    """型が仕様と違う場合のテスト。"""

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            dtw_distance([True, 1], [1])

    def test_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            dtw_distance(["1"], [1])

    def test_string_series_raises_type_error(self):
        # 文字列は数値の列ではない
        with self.assertRaises(TypeError):
            dtw_distance("123", [1])

    def test_none_series_raises_type_error(self):
        with self.assertRaises(TypeError):
            dtw_path(None, [1])


class TestWindowErrors(unittest.TestCase):
    """window の検査のテスト。"""

    def test_negative_window_raises_value_error(self):
        with self.assertRaises(ValueError):
            dtw_distance([1], [1], window=-1)

    def test_float_window_raises_type_error(self):
        with self.assertRaises(TypeError):
            dtw_distance([1], [1], window=1.0)

    def test_bool_window_raises_type_error(self):
        with self.assertRaises(TypeError):
            dtw_path([1], [1], window=True)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名のテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 別名は同じ関数オブジェクトを指す
        self.assertIs(日本語.DTW_距離, dtw_distance)
        self.assertIs(日本語.対応経路, dtw_path)

    def test_alias_gives_same_result(self):
        # 日本語の別名でも同じ結果になる
        self.assertEqual(日本語.DTW_距離([1, 3], [2]), 2.0)
        self.assertEqual(日本語.対応経路([1, 3], [2]), (2.0, [(0, 0), (1, 0)]))


if __name__ == "__main__":
    unittest.main()
