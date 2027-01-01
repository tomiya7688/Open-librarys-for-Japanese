# {
#   "責務": "cliffs_delta と日本語の別名の動作を unittest で確かめる",
#   "処理": "手計算の例、全部大きい・小さいの例、同じ値の寄与、空・非有限・bool・非数値の例外を検査する",
#   "引数": "なし",
#   "戻り値": "なし（unittest の結果で成否を返す）",
#   "エラー": "期待と違う結果や例外があれば失敗として報告する",
#   "補足": "discover -s で実行されるため、同じディレクトリのモジュールを直接 import する"
# }
import unittest

from jp_cliffs_delta import cliffs_delta
from 日本語 import クリフのデルタ


class TestCliffsDelta(unittest.TestCase):
    # {
    #   "責務": "手計算で求めた値と一致することを確かめる",
    #   "処理": "x=[1,2,3], y=[2,4] は (1-4)/6 = -0.5、x=[5], y=[1,2,5,7] は (2-1)/4 = 0.25 とする",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が一致しない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_hand_computed_examples(self):
        self.assertEqual(cliffs_delta([1, 2, 3], [2, 4]), -0.5)
        self.assertEqual(cliffs_delta([5], [1, 2, 5, 7]), 0.25)

    # {
    #   "責務": "x の全要素が y より大きい・小さい時に ±1.0 になることを確かめる",
    #   "処理": "全部 x > y で 1.0、逆の入力で -1.0 になるかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が一致しない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_all_greater_is_one_and_all_less_is_minus_one(self):
        self.assertEqual(cliffs_delta([4, 5, 6], [1, 2, 3]), 1.0)
        self.assertEqual(cliffs_delta([1, 2, 3], [4, 5, 6]), -1.0)

    # {
    #   "責務": "同じ値の組が寄与 0 になることを確かめる",
    #   "処理": "同じ値だけの列と、値が重なる列の組で 0.0 になるかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が一致しない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_equal_values_contribute_zero(self):
        self.assertEqual(cliffs_delta([1, 2], [1, 2]), 0.0)
        self.assertEqual(cliffs_delta([2, 2], [2, 2]), 0.0)

    # {
    #   "責務": "整数と小数が混ざった入力を正しく数えることを確かめる",
    #   "処理": "x=[1.5, 2.5], y=[1, 2] は (3-1)/4 = 0.5 になるかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が一致しない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_mixed_int_and_float(self):
        self.assertEqual(cliffs_delta([1.5, 2.5], [1, 2]), 0.5)

    # {
    #   "責務": "タプルも受け付けることを確かめる",
    #   "処理": "タプルの入力で手計算の値と一致するかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が一致しない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_tuple_input(self):
        self.assertEqual(cliffs_delta((3,), (1, 2)), 1.0)

    # {
    #   "責務": "日本語の別名が cliffs_delta と同じ関数であることを確かめる",
    #   "処理": "クリフのデルタ が cliffs_delta と同一で、結果も一致するかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "同一でない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_japanese_alias(self):
        self.assertIs(クリフのデルタ, cliffs_delta)
        self.assertEqual(クリフのデルタ([1, 2, 3], [2, 4]), -0.5)

    # {
    #   "責務": "空の入力で ValueError になることを確かめる",
    #   "処理": "x だけ空、y だけ空、両方空の時に ValueError を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            cliffs_delta([], [1])
        with self.assertRaises(ValueError):
            cliffs_delta([1], [])
        with self.assertRaises(ValueError):
            cliffs_delta([], [])

    # {
    #   "責務": "nan と inf を含む入力で ValueError になることを確かめる",
    #   "処理": "x に nan、x に inf、y に -inf を入れた時に ValueError を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            cliffs_delta([float("nan")], [1])
        with self.assertRaises(ValueError):
            cliffs_delta([float("inf")], [1])
        with self.assertRaises(ValueError):
            cliffs_delta([1], [float("-inf")])

    # {
    #   "責務": "bool を数値として扱わないことを確かめる",
    #   "処理": "x や y に True や False を入れた時に TypeError になるかを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            cliffs_delta([True], [1])
        with self.assertRaises(TypeError):
            cliffs_delta([1], [False])

    # {
    #   "責務": "数値の列でない入力で TypeError になることを確かめる",
    #   "処理": "文字列、None の要素、数値そのものを渡した時に TypeError を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ない場合は失敗する",
    #   "補足": "なし"
    # }
    def test_non_numeric_raises_type_error(self):
        with self.assertRaises(TypeError):
            cliffs_delta("abc", [1])
        with self.assertRaises(TypeError):
            cliffs_delta([None], [1])
        with self.assertRaises(TypeError):
            cliffs_delta(5, [1])


if __name__ == "__main__":
    unittest.main()
