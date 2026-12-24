"""jp_wilcoxon_signed の単体テストです。手計算の値と照合します。"""

import math
import unittest

from jp_wilcoxon_signed import wilcoxon_signed_rank
import 日本語


def _two_sided_p(z):
    # テスト用に両側 p 値を独立に求める（標準正規分布の累積分布を erf で計算）
    phi = 0.5 * (1.0 + math.erf(abs(z) / math.sqrt(2.0)))
    return 2.0 * (1.0 - phi)


class WilcoxonSignedRankTest(unittest.TestCase):
    def test_hand_example_without_ties(self):
        # d = x - y = [1, -2, 3, -4, 5]、|d| の順位は 1..5 で同順位なし
        # W+ = 1 + 3 + 5 = 9、W- = 2 + 4 = 6、W = 6
        # 平均 = 5*6/4 = 7.5、分散 = 5*6*11/24 = 13.75
        # z = (6 - 7.5 + 0.5) / sqrt(13.75)
        x = [1, -2, 3, -4, 5]
        y = [0, 0, 0, 0, 0]
        w, p = wilcoxon_signed_rank(x, y)
        self.assertEqual(w, 6.0)
        z = (6 - 7.5 + 0.5) / math.sqrt(13.75)
        self.assertAlmostEqual(p, _two_sided_p(z), places=12)

    def test_hand_example_with_ties(self):
        # d = [2, -2, 4, 0, 7, -2]、0 の組を除くと n = 5
        # |d| = [2, 2, 4, 7, 2]、2 が 3 個で同順位（順位 1,2,3 の平均 2）
        # 順位: 2→2, -2→2, 4→4, 7→5, -2→2
        # W+ = 2 + 4 + 5 = 11、W- = 2 + 2 = 4、W = 4
        # 同順位の補正 t = 3 で (27 - 3) / 48 = 0.5
        # 分散 = 5*6*11/24 - 0.5 = 13.25
        x = [5, 3, 8, 1, 9, 4]
        y = [3, 5, 4, 1, 2, 6]
        w, p = wilcoxon_signed_rank(x, y)
        self.assertEqual(w, 4.0)
        z = (4 - 7.5 + 0.5) / math.sqrt(13.25)
        self.assertAlmostEqual(p, _two_sided_p(z), places=12)

    def test_tie_correction_changes_p(self):
        # 同順位の補正がない場合の分散 13.75 と比べ、補正後の p 値が変わることを確認する
        x = [5, 3, 8, 1, 9, 4]
        y = [3, 5, 4, 1, 2, 6]
        _, p_corrected = wilcoxon_signed_rank(x, y)
        p_uncorrected = _two_sided_p((4 - 7.5 + 0.5) / math.sqrt(13.75))
        self.assertNotAlmostEqual(p_corrected, p_uncorrected, places=6)

    def test_zero_differences_are_removed(self):
        # d = [0, -2, 3, -4, 5, 0] の 0 を除くと n = 4、|d| の順位は 1..4
        # W+ = 2 + 4 = 6、W- = 1 + 3 = 4、W = 4、平均 5、分散 4*5*9/24 = 7.5
        x = [1, -2, 3, -4, 5, 7]
        y = [1, 0, 0, 0, 0, 7]
        w, p = wilcoxon_signed_rank(x, y)
        self.assertEqual(w, 4.0)
        z = (4 - 5 + 0.5) / math.sqrt(7.5)
        self.assertAlmostEqual(p, _two_sided_p(z), places=12)

    def test_swapping_inputs_gives_same_result(self):
        # x と y を入れ替えても差の符号が反転するだけで、W と p 値は同じ
        x = [5, 3, 8, 1, 9, 4]
        y = [3, 5, 4, 1, 2, 6]
        self.assertEqual(wilcoxon_signed_rank(x, y), wilcoxon_signed_rank(y, x))

    def test_returns_float_pair_in_range(self):
        w, p = wilcoxon_signed_rank([1.5, 2.5, 3.0, 4.2], [1.0, 2.0, 3.5, 4.0])
        self.assertIsInstance(w, float)
        self.assertIsInstance(p, float)
        self.assertGreaterEqual(p, 0.0)
        self.assertLessEqual(p, 1.0)

    def test_all_differences_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wilcoxon_signed_rank([1, 2, 3], [1, 2, 3])

    def test_length_mismatch_raises_value_error(self):
        with self.assertRaises(ValueError):
            wilcoxon_signed_rank([1, 2, 3], [1, 2])

    def test_non_numeric_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wilcoxon_signed_rank([1, "a"], [0, 0])

    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wilcoxon_signed_rank([1, None], [0, 0])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wilcoxon_signed_rank([True, 2], [0, 0])
        with self.assertRaises(TypeError):
            wilcoxon_signed_rank([1, 2], [False, 0])

    def test_non_iterable_raises_type_error(self):
        with self.assertRaises(TypeError):
            wilcoxon_signed_rank(5, [1])

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            wilcoxon_signed_rank([float("nan"), 2.0], [0.0, 0.0])

    def test_japanese_alias_is_same_function(self):
        self.assertIs(日本語.ウィルコクソン符号順位検定, wilcoxon_signed_rank)

    def test_japanese_alias_gives_same_result(self):
        x = [1, -2, 3, -4, 5]
        y = [0, 0, 0, 0, 0]
        self.assertEqual(日本語.ウィルコクソン符号順位検定(x, y), wilcoxon_signed_rank(x, y))


if __name__ == "__main__":
    unittest.main()
