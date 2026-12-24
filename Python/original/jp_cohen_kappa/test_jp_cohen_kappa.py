import importlib
import unittest

from jp_cohen_kappa import cohen_kappa


# {
#   "責務": { "CohenKappaTest": "cohen_kappa の値・例外・日本語の別名を手計算の値と照合して検証する" },
#   "処理": [
#     "手計算で求めた κ と照合する",
#     "完全一致・完全不一致・偶然に近い組を検証する",
#     "長さ違い・空・分母 0 の例外を検証する",
#     "日本語の別名が同じ関数を指すことを検証する"
#   ],
#   "補足": [
#     "unittest の標準ライブラリだけを使う",
#     "日本語のモジュール名は importlib で読み込む"
#   ]
# }
class CohenKappaTest(unittest.TestCase):
    # 手計算: n=4, 一致3, 偶然の一致 p_e=0.5 → κ=(0.75−0.5)/(1−0.5)=0.5
    def test_hand_computed_value(self):
        self.assertAlmostEqual(cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0]), 0.5)

    # 手計算: n=4, 一致2, p_e=0.5 → κ=(0.5−0.5)/0.5=0
    def test_chance_level_is_zero(self):
        self.assertAlmostEqual(cohen_kappa([1, 0, 1, 0], [1, 1, 0, 0]), 0.0)

    # 手計算: n=2, 一致0, p_e=0.5 → κ=(0−0.5)/0.5=−1
    def test_full_disagreement_is_minus_one(self):
        self.assertAlmostEqual(cohen_kappa([1, 0], [0, 1]), -1.0)

    # 手計算: n=4, 一致2, p_e=10/16 → κ=(0.5−0.625)/(0.375)=−1/3
    def test_string_labels(self):
        self.assertAlmostEqual(cohen_kappa(["y", "n", "y", "y"], ["y", "y", "y", "n"]), -1 / 3)

    # 完全一致は 1.0 になる
    def test_perfect_agreement_is_one(self):
        self.assertEqual(cohen_kappa([1, 2, 3], [1, 2, 3]), 1.0)

    # 戻り値は float である
    def test_returns_float(self):
        self.assertIsInstance(cohen_kappa([1, 0, 1], [1, 0, 0]), float)

    # 長さが違えば ValueError
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            cohen_kappa([1, 0], [1, 0, 1])

    # 空の列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            cohen_kappa([], [])

    # 偶然の一致の割合が 1（分母 0）なら ValueError
    def test_zero_denominator_raises(self):
        with self.assertRaises(ValueError):
            cohen_kappa([1, 1], [1, 1])

    # 日本語の別名は cohen_kappa と同じ関数を指す
    def test_japanese_alias_is_same_function(self):
        module = importlib.import_module("日本語")
        self.assertIs(module.コーエンのカッパ, cohen_kappa)

    # 日本語の別名で呼んでも同じ値になる
    def test_japanese_alias_gives_same_value(self):
        module = importlib.import_module("日本語")
        self.assertAlmostEqual(module.コーエンのカッパ([1, 1, 0, 0], [1, 0, 0, 0]), 0.5)


if __name__ == "__main__":
    unittest.main()
