# {
#   "責務": { "JpMrrTest": "mean_reciprocal_rank の計算結果、例外、日本語の別名を検証する" },
#   "フィールド": {},
#   "処理": [
#     "手計算の例と照合する",
#     "全問で 1 位なら 1.0 になることを確認する",
#     "正解の無い問い合わせが 0 として平均に入ることを確認する",
#     "空入力と型の例外を確認する",
#     "日本語の別名が同じ関数であることを確認する"
#   ]
# }
import importlib
import unittest

from jp_mrr import mean_reciprocal_rank


class JpMrrTest(unittest.TestCase):
    # 手計算の例: 1/2, 1, 0 の平均は 0.5
    def test_hand_calculated_example(self):
        ranked = [
            [False, True, False],
            [True],
            [False, False],
        ]
        self.assertAlmostEqual(mean_reciprocal_rank(ranked), 0.5)

    # 手計算の例: 1/3, 1, 0 の平均は 4/9
    def test_hand_calculated_example_with_third_rank(self):
        ranked = [
            [False, False, True],
            [True, False],
            [False, False],
        ]
        self.assertAlmostEqual(mean_reciprocal_rank(ranked), 4 / 9)

    # 全問で 1 位なら 1.0
    def test_all_first_place_is_one(self):
        ranked = [[True], [True, False], [True, True]]
        self.assertEqual(mean_reciprocal_rank(ranked), 1.0)

    # 最初の正解だけを使い、後の正解は無視する
    def test_only_first_correct_counts(self):
        self.assertAlmostEqual(mean_reciprocal_rank([[False, True, True]]), 0.5)

    # 正解の無い問い合わせは 0 として平均に入る
    def test_query_without_correct_answer_counts_as_zero(self):
        ranked = [[True], [False, False]]
        self.assertAlmostEqual(mean_reciprocal_rank(ranked), 0.5)

    # 内側の列が空の問い合わせも正解無しとして 0 になる
    def test_empty_inner_list_counts_as_zero(self):
        self.assertAlmostEqual(mean_reciprocal_rank([[], [True]]), 0.5)

    # 全問で正解が無ければ 0.0
    def test_all_queries_without_correct_answer_is_zero(self):
        self.assertEqual(mean_reciprocal_rank([[False], [False, False]]), 0.0)

    # int の 0 と 1 は真偽値として扱う
    def test_int_elements_are_treated_as_truthy(self):
        self.assertAlmostEqual(mean_reciprocal_rank([[0, 1], [1]]), 0.75)

    # 外側の列が空なら ValueError
    def test_empty_outer_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            mean_reciprocal_rank([])

    # bool・int 以外の要素は TypeError
    def test_non_bool_int_element_raises_type_error(self):
        for bad in ([[True, "x"]], [[1.0]], [[None]], [["True"]]):
            with self.subTest(ranked=bad):
                with self.assertRaises(TypeError):
                    mean_reciprocal_rank(bad)

    # 最初の正解より後ろの要素でも型が不正なら TypeError
    def test_invalid_type_after_first_correct_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_reciprocal_rank([[True, "x"]])

    # 日本語の別名は同じ関数オブジェクトを指す
    def test_japanese_alias_is_same_function(self):
        module = importlib.import_module("日本語")
        self.assertIs(module.平均逆順位, mean_reciprocal_rank)


if __name__ == "__main__":
    unittest.main()
