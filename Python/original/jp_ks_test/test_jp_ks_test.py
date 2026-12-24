# test_jp_ks_test.py
# jp_ks_test の二標本コルモゴロフ・スミルノフ検定を unittest で検証する。

import unittest

import jp_ks_test
import 日本語


#
# {
#   "責務": { "KsTwoSampleTest": "ks_two_sample の計算結果、例外、別名を検証する" },
#   "処理": [
#     "手計算の例と D・p 値を照合する",
#     "同一標本・明らかに異なる標本の結果を確認する",
#     "空・型・非有限値の例外を確認する",
#     "日本語の別名が英語名と同じ関数を指すことを確認する"
#   ]
# }
#
class KsTwoSampleTest(unittest.TestCase):

    #
    # {
    #   "責務": { "test_hand_example_D": "手計算の D と一致することを確認する" },
    #   "処理": ["x=[1,2,3,4], y=[3,4,5] の最大差は値 2 の時点の 2/4 - 0 = 0.5 である", "返された D と照合する"]
    # }
    #
    def test_hand_example_D(self):
        # 手計算: 値 2 の時点で F_x=2/4, F_y=0 なので差は 0.5（値 3 の時点の差 5/12 より大きい）
        d, _ = jp_ks_test.ks_two_sample([1, 2, 3, 4], [3, 4, 5])
        self.assertAlmostEqual(d, 0.5, places=12)

    #
    # {
    #   "責務": { "test_hand_example_p": "上記の例の漸近 p 値が近似式の値と一致することを確認する" },
    #   "処理": ["n_e=12/7 から λ を求める", "Kolmogorov 級数の値 約 0.61597 と照合する"]
    # }
    #
    def test_hand_example_p(self):
        _, p = jp_ks_test.ks_two_sample([1, 2, 3, 4], [3, 4, 5])
        # 手計算: n_e=12/7, λ=(√n_e+0.12+0.11/√n_e)*0.5 ≒ 0.7567, Q(λ) ≒ 0.61597
        self.assertAlmostEqual(p, 0.615966, delta=1e-5)

    #
    # {
    #   "責務": { "test_identical_samples": "同一の標本で D が 0、p が 1.0 になることを確認する" },
    #   "処理": ["同じ標本を二つ渡す", "D が 0、p が 1.0 であることを確認する"]
    # }
    #
    def test_identical_samples(self):
        d, p = jp_ks_test.ks_two_sample([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        self.assertEqual(d, 0.0)
        self.assertAlmostEqual(p, 1.0, places=12)

    #
    # {
    #   "責務": { "test_clearly_different_distributions": "明らかに違う分布で p 値が小さいことを確認する" },
    #   "処理": ["重ならない二つの標本を渡す", "D が 1.0、p が小さいことを確認する"]
    # }
    #
    def test_clearly_different_distributions(self):
        d, p = jp_ks_test.ks_two_sample(list(range(30)), list(range(100, 130)))
        self.assertEqual(d, 1.0)
        self.assertLess(p, 1e-6)

    #
    # {
    #   "責務": { "test_symmetry": "引数の順序を入れ替えても D と p が同じことを確認する" },
    #   "処理": ["x と y を入れ替えて呼ぶ", "D と p を比較する"]
    # }
    #
    def test_symmetry(self):
        a = jp_ks_test.ks_two_sample([1, 2, 3, 4], [3, 4, 5])
        b = jp_ks_test.ks_two_sample([3, 4, 5], [1, 2, 3, 4])
        self.assertAlmostEqual(a[0], b[0], places=12)
        self.assertAlmostEqual(a[1], b[1], places=12)

    #
    # {
    #   "責務": { "test_return_types": "戻り値が (float, float) であることを確認する" },
    #   "処理": ["整数の標本で呼ぶ", "戻り値の長さと各要素の型を確認する"]
    # }
    #
    def test_return_types(self):
        result = jp_ks_test.ks_two_sample([1, 2], [2, 3])
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], float)
        self.assertIsInstance(result[1], float)

    #
    # {
    #   "責務": { "test_empty_x_raises": "x が空のとき ValueError になることを確認する" },
    #   "処理": ["空の x を渡す", "ValueError を確認する"]
    # }
    #
    def test_empty_x_raises(self):
        with self.assertRaises(ValueError):
            jp_ks_test.ks_two_sample([], [1.0])

    #
    # {
    #   "責務": { "test_empty_y_raises": "y が空のとき ValueError になることを確認する" },
    #   "処理": ["空の y を渡す", "ValueError を確認する"]
    # }
    #
    def test_empty_y_raises(self):
        with self.assertRaises(ValueError):
            jp_ks_test.ks_two_sample([1.0], [])

    #
    # {
    #   "責務": { "test_non_numeric_raises": "数値以外の要素で TypeError になることを確認する" },
    #   "処理": ["文字列を含む x を渡す", "TypeError を確認する"]
    # }
    #
    def test_non_numeric_raises(self):
        with self.assertRaises(TypeError):
            jp_ks_test.ks_two_sample(["a", 1], [1.0])

    #
    # {
    #   "責務": { "test_non_sequence_raises": "列でない値で TypeError になることを確認する" },
    #   "処理": ["数値そのものを y に渡す", "TypeError を確認する"]
    # }
    #
    def test_non_sequence_raises(self):
        with self.assertRaises(TypeError):
            jp_ks_test.ks_two_sample([1.0], 5)

    #
    # {
    #   "責務": { "test_bool_raises": "bool の要素で TypeError になることを確認する" },
    #   "処理": ["True を含む y を渡す", "TypeError を確認する"]
    # }
    #
    def test_bool_raises(self):
        with self.assertRaises(TypeError):
            jp_ks_test.ks_two_sample([1.0], [True, 2.0])

    #
    # {
    #   "責務": { "test_nan_raises": "NaN を含むとき ValueError になることを確認する" },
    #   "処理": ["NaN を含む x を渡す", "ValueError を確認する"]
    # }
    #
    def test_nan_raises(self):
        with self.assertRaises(ValueError):
            jp_ks_test.ks_two_sample([float("nan"), 1.0], [1.0])

    #
    # {
    #   "責務": { "test_japanese_alias_matches": "日本語の別名が英語名と同じ関数を指すことを確認する" },
    #   "処理": ["識別子の別名を比較する", "辞書の別名を比較する", "別名経由の結果が一致することを確認する"]
    # }
    #
    def test_japanese_alias_matches(self):
        self.assertIs(日本語.コルモゴロフスミルノフ検定, jp_ks_test.ks_two_sample)
        self.assertIs(日本語.別名["コルモゴロフ・スミルノフ検定"], jp_ks_test.ks_two_sample)
        self.assertEqual(
            日本語.コルモゴロフスミルノフ検定([1, 2, 3, 4], [3, 4, 5]),
            jp_ks_test.ks_two_sample([1, 2, 3, 4], [3, 4, 5]),
        )


if __name__ == "__main__":
    unittest.main()
