# jp_f_measure の単体テスト。
# 手計算の例、調和平均との一致、不正な入力の例外を確認する。
import math
import unittest

from jp_f_measure import f_measure
import 日本語


# {
#   "責務": { "FMeasureTest": "f_measure の戻り値と例外を検証する" },
#   "フィールド": {},
#   "処理": ["手計算の例と照合する", "beta = 1 の調和平均と照合する", "不正な入力で例外が出ることを確認する"]
# }
class FMeasureTest(unittest.TestCase):

    # {
    #   "責務": { "test_hand_calculated_example": "手計算の例と一致することを確認する" },
    #   "処理": ["tp=2, fp=1, fn=1 の例で P=2/3, R=2/3, F=2/3 を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["P と R が等しいため F 値も 2/3 になる"]
    # }
    def test_hand_calculated_example(self):
        # tp=2, fp=1, fn=1 の例
        p, r, f = f_measure([1, 1, 0, 0, 1], [1, 0, 1, 0, 1], 1)
        self.assertAlmostEqual(p, 2 / 3)
        self.assertAlmostEqual(r, 2 / 3)
        self.assertAlmostEqual(f, 2 / 3)

    # {
    #   "責務": { "test_hand_calculated_example_beta_one": "beta = 1 の F 値が手計算と一致することを確認する" },
    #   "処理": ["tp=1, fp=1, fn=2 の例で P=1/2, R=1/3, F1=2/5 を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["F1 = 2PR / (P + R) = (1/3) / (5/6) = 2/5"]
    # }
    def test_hand_calculated_example_beta_one(self):
        # tp=1, fp=1, fn=2 の例
        p, r, f = f_measure([1, 1, 1, 0], [1, 0, 0, 1], 1)
        self.assertAlmostEqual(p, 1 / 2)
        self.assertAlmostEqual(r, 1 / 3)
        self.assertAlmostEqual(f, 2 / 5)

    # {
    #   "責務": { "test_hand_calculated_example_beta_two": "beta = 2 の F 値が手計算と一致することを確認する" },
    #   "処理": ["tp=1, fp=1, fn=2 の例で F2 = 5/14 を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["F2 = 5PR / (4P + R) = (5/6) / (7/3) = 5/14"]
    # }
    def test_hand_calculated_example_beta_two(self):
        # 同じ P と R で beta = 2 の F 値を確認する
        _, _, f = f_measure([1, 1, 1, 0], [1, 0, 0, 1], 2)
        self.assertAlmostEqual(f, 5 / 14)

    # {
    #   "責務": { "test_beta_one_matches_harmonic_mean": "beta = 1 の F 値が P と R の調和平均と一致することを確認する" },
    #   "処理": ["複数の例で 2PR / (P + R) と比較する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["P + R が 0 の例は除く"]
    # }
    def test_beta_one_matches_harmonic_mean(self):
        cases = [
            ([1, 1, 1, 0], [1, 0, 0, 1]),
            ([1, 0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 0, 0, 0]),
            ([0, 1, 1, 1], [1, 1, 1, 0]),
        ]
        for truth, predicted in cases:
            p, r, f = f_measure(truth, predicted, 1)
            # 調和平均 2PR / (P + R) と照合する
            self.assertAlmostEqual(f, 2 * p * r / (p + r))

    # {
    #   "責務": { "test_zero_denominators_return_zero": "分母が 0 の適合率・再現率・F値が 0.0 になることを確認する" },
    #   "処理": ["予測が全て 0 の例、正解が全て 0 の例、両方 0 の例を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["正解が陽性を含まない場合は再現率の分母が 0 になる"]
    # }
    def test_zero_denominators_return_zero(self):
        # 予測が全て 0 なら適合率の分母が 0
        self.assertEqual(f_measure([1, 0], [0, 0], 1), (0.0, 0.0, 0.0))
        # 正解が全て 0 なら再現率の分母が 0
        self.assertEqual(f_measure([0, 0], [1, 0], 1), (0.0, 0.0, 0.0))
        # 両方 0 の例
        self.assertEqual(f_measure([0, 0], [0, 0], 2), (0.0, 0.0, 0.0))
        # 空の入力も分母が 0 になる
        self.assertEqual(f_measure([], [], 1), (0.0, 0.0, 0.0))

    # {
    #   "責務": { "test_return_is_tuple_of_floats": "戻り値が (適合率, 再現率, F値) の float のタプルであることを確認する" },
    #   "処理": ["戻り値の型と要素数を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["完全一致の例では全て 1.0 になる"]
    # }
    def test_return_is_tuple_of_floats(self):
        result = f_measure([1, 0, 1], [1, 0, 1], 1)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 3)
        for value in result:
            self.assertIsInstance(value, float)
        self.assertEqual(result, (1.0, 1.0, 1.0))

    # {
    #   "責務": { "test_invalid_label_raises_value_error": "0 と 1 以外のラベルで ValueError になることを確認する" },
    #   "処理": ["正解側と予測側の両方で 2 と -1 を入れて確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "ValueError": "ラベルが 0 でも 1 でもない場合" }
    # }
    def test_invalid_label_raises_value_error(self):
        with self.assertRaises(ValueError):
            f_measure([2, 0], [1, 0], 1)
        with self.assertRaises(ValueError):
            f_measure([1, 0], [1, -1], 1)

    # {
    #   "責務": { "test_non_int_label_raises_type_error": "int 以外のラベルと bool のラベルで TypeError になることを確認する" },
    #   "処理": ["bool、小数、文字列のラベルを確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "TypeError": "ラベルが int 以外の場合（bool を含む）" }
    # }
    def test_non_int_label_raises_type_error(self):
        with self.assertRaises(TypeError):
            f_measure([True, 0], [1, 0], 1)
        with self.assertRaises(TypeError):
            f_measure([1.0, 0], [1, 0], 1)
        with self.assertRaises(TypeError):
            f_measure([1, "1"], [1, 0], 1)

    # {
    #   "責務": { "test_invalid_beta_raises_value_error": "0、負、有限でない beta で ValueError になることを確認する" },
    #   "処理": ["0、-1、nan、inf を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "ValueError": "beta が 0 以下、または有限でない場合" }
    # }
    def test_invalid_beta_raises_value_error(self):
        for beta in (0, -1, -0.5, math.nan, math.inf):
            with self.subTest(beta=beta):
                with self.assertRaises(ValueError):
                    f_measure([1, 0], [1, 0], beta)

    # {
    #   "責務": { "test_bool_beta_raises_type_error": "bool の beta で TypeError になることを確認する" },
    #   "処理": ["True と False を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "TypeError": "beta が bool の場合" }
    # }
    def test_bool_beta_raises_type_error(self):
        with self.assertRaises(TypeError):
            f_measure([1, 0], [1, 0], True)
        with self.assertRaises(TypeError):
            f_measure([1, 0], [1, 0], False)

    # {
    #   "責務": { "test_non_number_beta_raises_type_error": "数値でない beta で TypeError になることを確認する" },
    #   "処理": ["文字列と None を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "TypeError": "beta が実数でない場合" }
    # }
    def test_non_number_beta_raises_type_error(self):
        with self.assertRaises(TypeError):
            f_measure([1, 0], [1, 0], "1")
        with self.assertRaises(TypeError):
            f_measure([1, 0], [1, 0], None)

    # {
    #   "責務": { "test_length_mismatch_raises_value_error": "正解と予測の長さが違うと ValueError になることを確認する" },
    #   "処理": ["長さ 2 と 3 の組で確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "エラー": { "ValueError": "truth と predicted の長さが違う場合" }
    # }
    def test_length_mismatch_raises_value_error(self):
        with self.assertRaises(ValueError):
            f_measure([1, 0], [1, 0, 1], 1)

    # {
    #   "責務": { "test_japanese_alias_is_same_function": "日本語の別名 F値 が f_measure と同じ関数であることを確認する" },
    #   "処理": ["F値 と f_measure の同一性を確認する", "別名経由の計算結果を確認する"],
    #   "引数": { "self": "テストケース" },
    #   "戻り値": [],
    #   "補足": ["日本語.py は jp_f_measure.py の関数を再公開するだけ"]
    # }
    def test_japanese_alias_is_same_function(self):
        self.assertIs(日本語.F値, f_measure)
        self.assertEqual(日本語.F値([1, 1, 1, 0], [1, 0, 0, 1], 1), f_measure([1, 1, 1, 0], [1, 0, 0, 1], 1))


if __name__ == "__main__":
    unittest.main()
