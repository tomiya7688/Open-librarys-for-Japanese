"""jp_otsu の単体テスト（unittest）。

期待値は、設計書の規則（ビン分け・群間分散・境界の扱い）から手計算した値だけを書く。
"""

import unittest

import 日本語
from jp_otsu import otsu_threshold, split_by_otsu


class TestBimodal(unittest.TestCase):
    """2 峰性の分布で閾値が谷に入ることのテスト。"""

    def test_threshold_lies_between_two_peaks(self):
        # 0 付近と 10 付近の 2 峰。閾値は 0 以上 10 未満（谷の中）に入る
        values = [0.0] * 10 + [10.0] * 10
        threshold = otsu_threshold(values)
        self.assertGreaterEqual(threshold, 0)
        self.assertLess(threshold, 10)

    def test_split_separates_the_two_peaks(self):
        # 分割すると、0 の群と 10 の群がそれぞれ 1 つにまとまる
        low, high = split_by_otsu([0, 0, 0, 10, 10, 10])
        self.assertEqual(low, [0, 0, 0])
        self.assertEqual(high, [10, 10, 10])


class TestExactValue(unittest.TestCase):
    """手計算した値と一致することのテスト。"""

    def test_threshold_matches_hand_calculation(self):
        # values=[0,1,2,3], bins=2 なので幅は 1.5、境界は [1.5, 3]。
        # 度数は [2, 2] で、境界は 1.5 の 1 つだけ。閾値は 1.5
        self.assertEqual(otsu_threshold([0, 1, 2, 3], bins=2), 1.5)

    def test_split_matches_hand_calculation(self):
        # 閾値 1.5 以下が低群、超える値が高群
        self.assertEqual(split_by_otsu([0, 1, 2, 3], bins=2), ([0, 1], [2, 3]))

    def test_threshold_is_float(self):
        # 返り値は int でなく float
        self.assertIsInstance(otsu_threshold([1, 5]), float)


class TestSameValues(unittest.TestCase):
    """全ての値が同じ列の扱いのテスト。"""

    def test_threshold_is_the_common_value(self):
        # 全て 3 の列は、閾値として 3.0 を返す
        self.assertEqual(otsu_threshold([3, 3, 3]), 3.0)

    def test_split_puts_all_values_in_low_group(self):
        # 全て同じなら、低群が全て、高群は空になる
        self.assertEqual(split_by_otsu([3, 3]), ([3, 3], []))


class TestSplitOrder(unittest.TestCase):
    """分割が元の順序を保つことのテスト。"""

    def test_split_keeps_original_order(self):
        # 低群と高群の中で、元の並び順が保たれる
        low, high = split_by_otsu([10, 0, 10, 0], bins=2)
        self.assertEqual(low, [0, 0])
        self.assertEqual(high, [10, 10])


class TestTuple(unittest.TestCase):
    """tuple も列として受け付けることのテスト。"""

    def test_tuple_input_is_accepted(self):
        # tuple は list と同じ結果になる
        self.assertEqual(otsu_threshold((0, 1, 2, 3), bins=2), 1.5)


class TestEmptyAndNonFinite(unittest.TestCase):
    """空・NaN・無限大・巨大な int が ValueError になることのテスト。"""

    def test_empty_values_raise_value_error(self):
        # 空の列は ValueError
        with self.assertRaises(ValueError):
            otsu_threshold([])
        with self.assertRaises(ValueError):
            split_by_otsu([])

    def test_nan_raises_value_error(self):
        # NaN を含む列は ValueError
        with self.assertRaises(ValueError):
            otsu_threshold([1.0, float("nan")])

    def test_infinity_raises_value_error(self):
        # 無限大を含む列は ValueError
        with self.assertRaises(ValueError):
            split_by_otsu([1.0, float("inf")])

    def test_huge_int_raises_value_error(self):
        # float に変換できない巨大な int は ValueError
        with self.assertRaises(ValueError):
            otsu_threshold([10 ** 400, 0])


class TestBinsRange(unittest.TestCase):
    """bins の範囲のテスト。"""

    def test_bins_below_two_raises_value_error(self):
        # bins は 2 以上。1 や 0 は ValueError
        for bad in (1, 0, -5):
            with self.subTest(bins=bad):
                with self.assertRaises(ValueError):
                    otsu_threshold([1, 2], bins=bad)

    def test_bins_two_is_accepted(self):
        # 境界の値 2 は範囲内
        otsu_threshold([1, 2], bins=2)

    def test_bins_not_int_raises_type_error(self):
        # float や str の bins は TypeError
        for bad in (2.0, "2", None):
            with self.subTest(bins=bad):
                with self.assertRaises(TypeError):
                    split_by_otsu([1, 2], bins=bad)

    def test_bins_bool_raises_type_error(self):
        # bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            otsu_threshold([1, 2], bins=True)


class TestTypeError(unittest.TestCase):
    """型違いが TypeError になることのテスト。"""

    def test_values_not_list_or_tuple_raises_type_error(self):
        # 単独の数値、str、None は列として扱わない
        for bad in (5, "123", None):
            with self.subTest(values=bad):
                with self.assertRaises(TypeError):
                    otsu_threshold(bad)

    def test_element_not_number_raises_type_error(self):
        # 文字列や None を含む列は TypeError
        with self.assertRaises(TypeError):
            otsu_threshold([1, "2"])
        with self.assertRaises(TypeError):
            split_by_otsu([1, None])

    def test_bool_element_raises_type_error(self):
        # bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            otsu_threshold([True, 2])


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # 大津の閾値 と 大津の分割 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.大津の閾値, otsu_threshold)
        self.assertIs(日本語.大津の分割, split_by_otsu)


if __name__ == "__main__":
    unittest.main()
