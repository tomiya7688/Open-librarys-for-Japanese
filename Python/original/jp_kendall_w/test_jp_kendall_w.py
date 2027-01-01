# jp_kendall_w の単体テストです。
# 手計算の例、完全一致、例外の条件を標準の unittest で確認します。

import unittest

from jp_kendall_w import kendall_w
import 日本語


# {
#   "責務": { "TestKendallW": "kendall_w の計算結果と例外の条件を検証する" },
#   "フィールド": {},
#   "補足": [
#     "python3 -I -m unittest discover -s Python/original/jp_kendall_w -p \"test_*.py\" で実行する"
#   ]
# }
class TestKendallW(unittest.TestCase):

    # {
    #   "責務": { "test_hand_calculation_example": "手計算の例と一致することを確認する" },
    #   "処理": [
    #     "3 人 3 対象の例を与える",
    #     "R = [3, 7, 8], S = 14, W = 168 / 216 = 7 / 9 になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_hand_calculation_example(self):
        rankings = [[1, 2, 3], [1, 2, 3], [1, 3, 2]]
        self.assertAlmostEqual(kendall_w(rankings), 7 / 9, places=12)

    # {
    #   "責務": { "test_hand_calculation_two_evaluators": "2 人 3 対象の手計算の例を確認する" },
    #   "処理": [
    #     "R = [2, 5, 5], S = 6, W = 72 / 96 = 0.75 になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_hand_calculation_two_evaluators(self):
        self.assertAlmostEqual(kendall_w([[1, 2, 3], [1, 3, 2]]), 0.75, places=12)

    # {
    #   "責務": { "test_complete_agreement_is_one": "全員の順位が完全に一致すると 1.0 になることを確認する" },
    #   "処理": [
    #     "3 人が 4 対象で同じ順位を付けた場合を与える",
    #     "戻り値が誤差なく 1.0 であることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_complete_agreement_is_one(self):
        rankings = [[1, 2, 3, 4], [1, 2, 3, 4], [1, 2, 3, 4]]
        self.assertEqual(kendall_w(rankings), 1.0)

    # {
    #   "責務": { "test_complete_agreement_reversed_is_one": "全員が同じ逆順でも 1.0 になることを確認する" },
    #   "処理": [
    #     "5 人が 3 対象で同じ逆順を付けた場合を与える",
    #     "戻り値が 1.0 であることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_complete_agreement_reversed_is_one(self):
        rankings = [[3, 2, 1]] * 5
        self.assertEqual(kendall_w(rankings), 1.0)

    # {
    #   "責務": { "test_no_agreement_is_zero": "順位和が全対象で等しい場合に 0.0 になることを確認する" },
    #   "処理": [
    #     "2 人が正反対の順位を付けた場合を与える",
    #     "R がすべて等しく S = 0 となり、戻り値が 0.0 であることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_no_agreement_is_zero(self):
        self.assertEqual(kendall_w([[1, 2, 3], [3, 2, 1]]), 0.0)

    # {
    #   "責務": { "test_returns_float": "戻り値が float であることを確認する" },
    #   "処理": [
    #     "完全一致の例と手計算の例の戻り値の型を確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_returns_float(self):
        self.assertIsInstance(kendall_w([[1, 2], [1, 2]]), float)
        self.assertIsInstance(kendall_w([[1, 2, 3], [1, 3, 2]]), float)

    # {
    #   "責務": { "test_japanese_alias_is_same_function": "日本語の別名が kendall_w と同じ関数を指すことを確認する" },
    #   "処理": [
    #     "ケンドールのW が kendall_w と同一のオブジェクトであることを確認する",
    #     "別名経由の計算結果が一致することを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_japanese_alias_is_same_function(self):
        self.assertIs(日本語.ケンドールのW, kendall_w)
        rankings = [[1, 2, 3], [1, 2, 3], [1, 3, 2]]
        self.assertAlmostEqual(日本語.ケンドールのW(rankings), 7 / 9, places=12)

    # {
    #   "責務": { "test_too_few_evaluators_raises": "評価者が 2 人未満の時に ValueError になることを確認する" },
    #   "処理": [
    #     "評価者 1 人の例を与える",
    #     "ValueError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_too_few_evaluators_raises(self):
        with self.assertRaises(ValueError):
            kendall_w([[1, 2, 3]])
        with self.assertRaises(ValueError):
            kendall_w([])

    # {
    #   "責務": { "test_too_few_objects_raises": "対象が 2 つ未満の時に ValueError になることを確認する" },
    #   "処理": [
    #     "対象 1 つの例を与える",
    #     "ValueError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_too_few_objects_raises(self):
        with self.assertRaises(ValueError):
            kendall_w([[1], [1]])

    # {
    #   "責務": { "test_length_mismatch_raises": "評価者ごとの順位の長さが違う時に ValueError になることを確認する" },
    #   "処理": [
    #     "長さ 3 と長さ 2 の順位を与える",
    #     "ValueError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            kendall_w([[1, 2, 3], [1, 2]])

    # {
    #   "責務": { "test_rank_out_of_range_raises": "順位が 1 以上 n 以下の範囲外の時に ValueError になることを確認する" },
    #   "処理": [
    #     "0 を含む例と n を超える例を与える",
    #     "どちらも ValueError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_rank_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            kendall_w([[0, 2, 3], [1, 2, 3]])
        with self.assertRaises(ValueError):
            kendall_w([[1, 2, 4], [1, 2, 3]])

    # {
    #   "責務": { "test_rank_type_raises": "順位が bool・非整数の時に TypeError になることを確認する" },
    #   "処理": [
    #     "bool、float、文字列の順位を与える",
    #     "TypeError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_rank_type_raises(self):
        with self.assertRaises(TypeError):
            kendall_w([[True, 2], [1, 2]])
        with self.assertRaises(TypeError):
            kendall_w([[1.0, 2], [1, 2]])
        with self.assertRaises(TypeError):
            kendall_w([["1", 2], [1, 2]])

    # {
    #   "責務": { "test_container_type_raises": "rankings や各順位の型が list・tuple でない時に TypeError になることを確認する" },
    #   "処理": [
    #     "rankings が文字列の例を与える",
    #     "評価者の順位が整数の例を与える",
    #     "どちらも TypeError になることを確認する"
    #   ],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {},
    #   "補足": []
    # }
    def test_container_type_raises(self):
        with self.assertRaises(TypeError):
            kendall_w("12")
        with self.assertRaises(TypeError):
            kendall_w([1, 2])


if __name__ == "__main__":
    unittest.main()
