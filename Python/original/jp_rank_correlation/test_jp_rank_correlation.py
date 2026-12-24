# jp_rank_correlation の単体テストです。
# 手計算の値との照合、±1 の確認、同順位の扱い、例外を確かめます。

import math
import unittest

from jp_rank_correlation import spearman, kendall_tau_b
import 日本語


# {
#   "責務": { "RankCorrelationTest": "順位相関の計算結果と例外をまとめて確かめる" },
#   "処理": ["手計算の値と照合する", "完全一致・完全逆順で ±1 を確かめる", "同順位を含む値を確かめる", "不正な入力で例外が出ることを確かめる"]
# }
class RankCorrelationTest(unittest.TestCase):

    # {
    #   "責務": { "test_spearman_hand_value": "同順位を含む数列のスピアマンの値が手計算と一致する" },
    #   "処理": ["x の順位は 1..5、y の順位は 1, 2, 3.5, 5, 3.5 と求める", "ピアソンの式で 8/√95 を得る"]
    # }
    def test_spearman_hand_value(self):
        # y = [5,6,7,8,7] の 7 は同順位で 3.5 位
        r = spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7])
        self.assertAlmostEqual(r, 8 / math.sqrt(95), places=12)

    # {
    #   "責務": { "test_spearman_without_ties_hand_value": "同順位がない場合のスピアマンが公式 1 − 6Σd²/(n(n²−1)) と一致する" },
    #   "処理": ["順位差 d は全て 1 で Σd² = 4 と求める", "n = 4 で 1 − 24/60 = 0.6 を得る"]
    # }
    def test_spearman_without_ties_hand_value(self):
        r = spearman([1, 2, 3, 4], [2, 1, 4, 3])
        self.assertAlmostEqual(r, 0.6, places=12)

    # {
    #   "責務": { "test_spearman_perfect_agreement": "完全一致の順序で ρ が 1 になる" },
    #   "処理": ["同じ順の二つの数列を渡す", "戻り値が 1 に近いことを確かめる"]
    # }
    def test_spearman_perfect_agreement(self):
        self.assertAlmostEqual(spearman([1, 2, 3, 4, 5], [10, 20, 30, 40, 50]), 1.0, places=12)

    # {
    #   "責務": { "test_spearman_perfect_reverse": "完全逆順で ρ が −1 になる" },
    #   "処理": ["逆順の二つの数列を渡す", "戻り値が −1 に近いことを確かめる"]
    # }
    def test_spearman_perfect_reverse(self):
        self.assertAlmostEqual(spearman([1, 2, 3, 4, 5], [50, 40, 30, 20, 10]), -1.0, places=12)

    # {
    #   "責務": { "test_spearman_is_not_affected_by_monotone_transform": "単調な変換をしても順位が同じなら ρ も同じになる" },
    #   "処理": ["y を 2 倍に変えて順序を保つ", "元の結果と同じ値になることを確かめる"]
    # }
    def test_spearman_is_not_affected_by_monotone_transform(self):
        x = [1, 2, 3, 4, 5]
        y = [5, 6, 7, 8, 7]
        y2 = [v * 2 + 100 for v in y]
        self.assertAlmostEqual(spearman(x, y), spearman(x, y2), places=12)

    # {
    #   "責務": { "test_kendall_tau_b_tie_in_y": "y だけに同順位がある場合の τ-b が手計算と一致する" },
    #   "処理": ["一致 8 組、不一致 0 組、y だけの同順位 2 組と求める", "(8 − 0)/√(10 × 8) = √0.8 を得る"]
    # }
    def test_kendall_tau_b_tie_in_y(self):
        tau = kendall_tau_b([1, 2, 3, 4, 5], [1, 2, 2, 3, 3])
        self.assertAlmostEqual(tau, math.sqrt(0.8), places=12)

    # {
    #   "責務": { "test_kendall_tau_b_mixed_ties": "x と y の両方に同順位があり不一致も含む場合の τ-b が手計算と一致する" },
    #   "処理": ["一致 3 組、不一致 1 組、x だけの同順位 1 組、y だけの同順位 1 組と求める", "(3 − 1)/√(5 × 5) = 0.4 を得る"]
    # }
    def test_kendall_tau_b_mixed_ties(self):
        tau = kendall_tau_b([1, 1, 2, 3], [1, 2, 1, 3])
        self.assertAlmostEqual(tau, 0.4, places=12)

    # {
    #   "責務": { "test_kendall_tau_b_perfect": "完全一致で τ-b が 1、完全逆順で −1 になる" },
    #   "処理": ["同順の数列と逆順の数列でそれぞれ計算する", "1 と −1 に近いことを確かめる"]
    # }
    def test_kendall_tau_b_perfect(self):
        self.assertAlmostEqual(kendall_tau_b([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, places=12)
        self.assertAlmostEqual(kendall_tau_b([1, 2, 3, 4], [4, 3, 2, 1]), -1.0, places=12)

    # {
    #   "責務": { "test_japanese_aliases": "日本語の別名が英語名と同じ関数を指す" },
    #   "処理": ["別名の参照先が同じ関数であることを確かめる"]
    # }
    def test_japanese_aliases(self):
        self.assertIs(日本語.スピアマン, spearman)
        self.assertIs(日本語.ケンドール_タウ_B, kendall_tau_b)

    # {
    #   "責務": { "test_length_mismatch_raises": "長さが違う数列で ValueError になる" },
    #   "処理": ["両関数に長さの違う数列を渡す", "ValueError が出ることを確かめる"]
    # }
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            spearman([1, 2, 3], [1, 2])
        with self.assertRaises(ValueError):
            kendall_tau_b([1, 2, 3], [1, 2])

    # {
    #   "責務": { "test_too_short_raises": "要素数が 2 未満の数列で ValueError になる" },
    #   "処理": ["空の数列と要素 1 個の数列を渡す", "ValueError が出ることを確かめる"]
    # }
    def test_too_short_raises(self):
        with self.assertRaises(ValueError):
            spearman([], [])
        with self.assertRaises(ValueError):
            kendall_tau_b([1], [2])

    # {
    #   "責務": { "test_zero_variance_raises": "全要素が同じ数列で ValueError になる" },
    #   "処理": ["x か y のどちらかを全て同じ値にする", "両関数で ValueError が出ることを確かめる"]
    # }
    def test_zero_variance_raises(self):
        with self.assertRaises(ValueError):
            spearman([1, 1, 1], [1, 2, 3])
        with self.assertRaises(ValueError):
            spearman([1, 2, 3], [5, 5, 5])
        with self.assertRaises(ValueError):
            kendall_tau_b([2, 2, 2], [1, 2, 3])
        with self.assertRaises(ValueError):
            kendall_tau_b([1, 2, 3], [4, 4, 4])

    # {
    #   "責務": { "test_nan_raises": "NaN を含む入力で ValueError になる" },
    #   "処理": ["x と y のそれぞれに NaN を入れる", "両関数で ValueError が出ることを確かめる"]
    # }
    def test_nan_raises(self):
        nan = float("nan")
        with self.assertRaises(ValueError):
            spearman([1.0, nan, 3.0], [1.0, 2.0, 3.0])
        with self.assertRaises(ValueError):
            kendall_tau_b([1.0, 2.0, 3.0], [1.0, nan, 3.0])

    # {
    #   "責務": { "test_infinity_raises": "無限大を含む入力で ValueError になる" },
    #   "処理": ["無限大を含む数列を渡す", "両関数で ValueError が出ることを確かめる"]
    # }
    def test_infinity_raises(self):
        inf = float("inf")
        with self.assertRaises(ValueError):
            spearman([1.0, inf, 3.0], [1.0, 2.0, 3.0])
        with self.assertRaises(ValueError):
            kendall_tau_b([1.0, 2.0, 3.0], [1.0, -inf, 3.0])


if __name__ == "__main__":
    unittest.main()
