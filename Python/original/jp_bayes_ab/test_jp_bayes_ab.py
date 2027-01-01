"""jp_bayes_ab の単体テストです。"""

import importlib
import unittest

from jp_bayes_ab import prob_b_better


# {
#   "責務": "prob_b_better と別名の動作を検証する",
#   "処理": "同じ成績、明確な差、再現性、不正な値、型、別名の一致を確認する",
#   "引数": "なし（unittest が実行する）",
#   "戻り値": "なし",
#   "エラー": "検証が失敗すると AssertionError を報告する",
#   "補足": "seed を固定しているため、結果は毎回同じになる"
# }
class TestProbBBetter(unittest.TestCase):

    def test_same_record_is_near_half(self):
        # 同じ成績なら、B が A より良い確率はおよそ 0.5 になる
        p = prob_b_better(10, 100, 10, 100, 10000, 1)
        self.assertGreaterEqual(p, 0.45)
        self.assertLessEqual(p, 0.55)

    def test_clear_difference_is_near_one(self):
        # B の成功率が明らかに高ければ、0.99 以上になる
        p = prob_b_better(10, 100, 50, 100, 10000, 1)
        self.assertGreaterEqual(p, 0.99)

    def test_same_seed_gives_same_result(self):
        # seed を固定すると、同じ値が返る
        p1 = prob_b_better(10, 100, 12, 100, 2000, 42)
        p2 = prob_b_better(10, 100, 12, 100, 2000, 42)
        self.assertEqual(p1, p2)

    def test_result_is_float_in_range(self):
        # 戻り値は 0 以上 1 以下の float である
        p = prob_b_better(3, 10, 7, 10, 500, 0)
        self.assertIsInstance(p, float)
        self.assertGreaterEqual(p, 0.0)
        self.assertLessEqual(p, 1.0)

    def test_success_exceeds_trials_raises(self):
        # 成功数が試行数を超えると ValueError
        with self.assertRaises(ValueError):
            prob_b_better(11, 10, 1, 10, 100, 0)
        with self.assertRaises(ValueError):
            prob_b_better(1, 10, 11, 10, 100, 0)

    def test_zero_trials_raises(self):
        # 試行数 0 は ValueError
        with self.assertRaises(ValueError):
            prob_b_better(0, 0, 1, 10, 100, 0)
        with self.assertRaises(ValueError):
            prob_b_better(1, 10, 0, 0, 100, 0)

    def test_negative_success_raises(self):
        # 成功数が負なら ValueError
        with self.assertRaises(ValueError):
            prob_b_better(-1, 10, 1, 10, 100, 0)

    def test_zero_samples_raises(self):
        # samples 0 は ValueError
        with self.assertRaises(ValueError):
            prob_b_better(1, 10, 1, 10, 0, 0)

    def test_bool_raises_type_error(self):
        # bool は int として扱わず TypeError
        with self.assertRaises(TypeError):
            prob_b_better(True, 10, 1, 10, 100, 0)
        with self.assertRaises(TypeError):
            prob_b_better(1, 10, 1, 10, True, 0)
        with self.assertRaises(TypeError):
            prob_b_better(1, 10, 1, 10, 100, True)

    def test_wrong_type_raises_type_error(self):
        # float や文字列は TypeError
        with self.assertRaises(TypeError):
            prob_b_better(1.0, 10, 1, 10, 100, 0)
        with self.assertRaises(TypeError):
            prob_b_better(1, 10, 1, 10, 100, "0")

    def test_alias_matches_english_name(self):
        # 日本語の別名は英語名と同じ結果を返す
        alias_module = importlib.import_module("日本語")
        alias = alias_module.ベイズA_B比較
        self.assertIs(alias, prob_b_better)
        self.assertEqual(
            alias(10, 100, 20, 100, 1000, 7),
            prob_b_better(10, 100, 20, 100, 1000, 7),
        )


if __name__ == "__main__":
    unittest.main()
