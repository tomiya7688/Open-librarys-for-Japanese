"""jp_average_precision の単体テスト。"""

import importlib
import unittest

from jp_average_precision import average_precision


# {
#   "責務": { "TestAveragePrecision": "average_precision の計算結果、例外、日本語の別名を検証する" },
#   "処理": [
#     "手計算の例と照合する",
#     "全部正解、正解無しの境界値を検証する",
#     "空と型の例外を検証する",
#     "日本語の別名が同じ関数を指すことを検証する"
#   ]
# }
class TestAveragePrecision(unittest.TestCase):
    # {
    #   "責務": { "test_hand_calculated_examples": "手計算の例と一致することを確認する" },
    #   "処理": ["[T, F, T] は 5/6 になることを確認する", "[F, T, T, F, T] は 53/90 になることを確認する"]
    # }
    def test_hand_calculated_examples(self):
        # 順位 1 と 3 が正解: (1/1 + 2/3) / 2 = 5/6
        self.assertAlmostEqual(average_precision([True, False, True]), 5 / 6)
        # 順位 2, 3, 5 が正解: (1/2 + 2/3 + 3/5) / 3 = 53/90
        self.assertAlmostEqual(average_precision([False, True, True, False, True]), 53 / 90)
        # 正解が最後だけ: (1/2) / 1 = 0.5
        self.assertAlmostEqual(average_precision([False, True]), 0.5)

    # {
    #   "責務": { "test_all_relevant_is_one": "全部正解のとき 1.0 になることを確認する" },
    #   "処理": ["長さの異なる全正解の列を渡す", "1.0 と一致することを確認する"]
    # }
    def test_all_relevant_is_one(self):
        self.assertEqual(average_precision([True]), 1.0)
        self.assertEqual(average_precision([True, True, True]), 1.0)
        self.assertEqual(average_precision([True] * 10), 1.0)

    # {
    #   "責務": { "test_no_relevant_is_zero": "正解が無いとき 0.0 になることを確認する" },
    #   "処理": ["全部不正解の列を渡す", "0.0 と一致することを確認する"]
    # }
    def test_no_relevant_is_zero(self):
        self.assertEqual(average_precision([False]), 0.0)
        self.assertEqual(average_precision([False, False, False]), 0.0)

    # {
    #   "責務": { "test_empty_raises_value_error": "空の列で ValueError になることを確認する" },
    #   "処理": ["空リストを渡す", "ValueError が送出されることを確認する"]
    # }
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            average_precision([])

    # {
    #   "責務": { "test_non_bool_raises_type_error": "bool 以外の要素で TypeError になることを確認する" },
    #   "処理": [
    #     "int の 1 と 0 を含む列を拒否することを確認する",
    #     "文字列と None を含む列を拒否することを確認する"
    #   ]
    # }
    def test_non_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            average_precision([True, 1])
        with self.assertRaises(TypeError):
            average_precision([1, 0])
        with self.assertRaises(TypeError):
            average_precision(["True"])
        with self.assertRaises(TypeError):
            average_precision([True, None])

    # {
    #   "責務": { "test_japanese_alias_is_same_function": "日本語の別名が英語名と同じ関数を指すことを確認する" },
    #   "処理": ["日本語.py を読み込む", "平均適合率 が average_precision と同一であることを確認する"]
    # }
    def test_japanese_alias_is_same_function(self):
        ja = importlib.import_module("日本語")
        self.assertIs(ja.平均適合率, average_precision)
        self.assertAlmostEqual(ja.平均適合率([True, False, True]), 5 / 6)


if __name__ == "__main__":
    unittest.main()
