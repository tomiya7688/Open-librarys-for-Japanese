import unittest

from jp_roc_auc import roc_auc
from 日本語 import ROC曲線下面積


# {
#   "責務": { "TestRocAuc": "roc_auc の計算結果と入力検証の例外を確かめる" },
#   "処理": ["手計算の例と照合する", "完全分離・逆順・同点の扱いを確かめる", "不正な入力で ValueError になることを確かめる"]
# }
class TestRocAuc(unittest.TestCase):

    # 手計算の例: 陽性 0.9, 0.6 / 陰性 0.8, 0.4 の 4 組のうち 3 組が勝つので 0.75
    def test_hand_calculated_example(self):
        self.assertAlmostEqual(roc_auc([1, 0, 1, 0], [0.9, 0.8, 0.6, 0.4]), 0.75)

    # 同点を含む手計算の例: 陽性 0.8, 0.5 / 陰性 0.5, 0.2 の組は 2 + 1.5 = 3.5 / 4 = 0.875
    def test_hand_calculated_example_with_tie(self):
        self.assertAlmostEqual(roc_auc([1, 1, 0, 0], [0.8, 0.5, 0.5, 0.2]), 0.875)

    # 完全分離（陽性が全て陰性より大きい）は 1.0
    def test_perfect_separation_is_one(self):
        self.assertEqual(roc_auc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]), 1.0)

    # 逆順（陽性が全て陰性より小さい）は 0.0
    def test_reversed_order_is_zero(self):
        self.assertEqual(roc_auc([1, 1, 0, 0], [0.1, 0.2, 0.8, 0.9]), 0.0)

    # 全て同点なら、どの組も 0.5 として数えるので 0.5
    def test_all_tied_scores_is_half(self):
        self.assertEqual(roc_auc([1, 0, 1, 0], [0.5, 0.5, 0.5, 0.5]), 0.5)

    # 同点の組だけが 0.5 として加算されることを確かめる（陽性 1 と陰性 1 が同点、陽性 2 は陰性より大）
    def test_tie_counts_half_pair(self):
        self.assertAlmostEqual(roc_auc([1, 0, 1], [0.3, 0.3, 0.7]), 0.75)

    # 順位の和による計算が、組の総当たりの定義と一致することを確かめる
    def test_matches_pairwise_definition(self):
        labels = [1, 0, 0, 1, 1, 0, 1, 0, 0, 1]
        scores = [0.4, 0.2, 0.4, 0.9, 0.1, 0.6, 0.4, 0.3, 0.9, 0.7]
        positives = [s for s, y in zip(scores, labels) if y == 1]
        negatives = [s for s, y in zip(scores, labels) if y == 0]
        wins = 0.0
        for p in positives:
            for n in negatives:
                if p > n:
                    wins += 1.0
                elif p == n:
                    wins += 0.5
        expected = wins / (len(positives) * len(negatives))
        self.assertAlmostEqual(roc_auc(labels, scores), expected)

    # 日本語の別名は同じ関数を指す
    def test_japanese_alias_is_same_function(self):
        self.assertIs(ROC曲線下面積, roc_auc)
        self.assertEqual(ROC曲線下面積([1, 0], [0.9, 0.1]), 1.0)

    # ラベルが 0/1 以外なら ValueError
    def test_label_other_than_zero_or_one_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([1, 2, 0], [0.1, 0.2, 0.3])

    # 小数のラベルも 0/1 以外なので ValueError
    def test_fractional_label_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([1, 0.5, 0], [0.1, 0.2, 0.3])

    # 陽性が無ければ ValueError
    def test_no_positive_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([0, 0, 0], [0.1, 0.2, 0.3])

    # 陰性が無ければ ValueError
    def test_no_negative_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([1, 1], [0.1, 0.2])

    # 長さが違えば ValueError
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([1, 0, 1], [0.1, 0.2])

    # 空の入力は ValueError
    def test_empty_input_raises(self):
        with self.assertRaises(ValueError):
            roc_auc([], [])


if __name__ == "__main__":
    unittest.main()
