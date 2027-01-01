# {
#   "責務": { "TestMcnemarTest": "mcnemar_test の統計量・p値・例外を手計算の例と照合して検証する" },
#   "処理": [
#     "手計算できる不一致の組み合わせで統計量とp値を照合する",
#     "完全一致の場合に統計量0.0とp値1.0になることを確認する",
#     "長さ違い・空・bool 以外の要素・bool 以外の continuity で例外が出ることを確認する",
#     "日本語の別名が英語名と同じ関数を指すことを確認する"
#   ],
#   "補足": [
#     "期待値は標準正規分布の上側確率から手計算した値を使う",
#     "例: b=4, c=0 のとき統計量は16/4=4.0、補正ありは(4-1)^2/4=2.25"
#   ]
# }
import unittest

from jp_mcnemar import mcnemar_test
from 日本語 import マクネマー検定


class TestMcnemarTest(unittest.TestCase):
    # 手計算の例と照合する（b=1, c=0, 補正なし）
    def test_one_discordant_pair_without_continuity(self):
        a = [True, False]
        b = [False, False]
        statistic, p_value = mcnemar_test(a, b, False)
        self.assertAlmostEqual(statistic, 1.0, places=12)
        self.assertAlmostEqual(p_value, 0.3173105078629141, places=10)

    # 手計算の例と照合する（b=4, c=0, 補正なし）: 統計量16/4=4.0
    def test_four_discordant_without_continuity(self):
        a = [True, True, True, True]
        b = [False, False, False, False]
        statistic, p_value = mcnemar_test(a, b, False)
        self.assertAlmostEqual(statistic, 4.0, places=12)
        self.assertAlmostEqual(p_value, 0.0455002638963584, places=10)

    # 手計算の例と照合する（b=4, c=0, 補正あり）: 統計量(4-1)^2/4=2.25
    def test_four_discordant_with_continuity(self):
        a = [True, True, True, True]
        b = [False, False, False, False]
        statistic, p_value = mcnemar_test(a, b, True)
        self.assertAlmostEqual(statistic, 2.25, places=12)
        self.assertAlmostEqual(p_value, 0.1336144025377162, places=10)

    # 補正の有無で統計量が補正量どおり変わることを確認する（b=10, c=2）
    def test_continuity_changes_statistic(self):
        a = [True] * 10 + [False] * 2 + [True] * 3
        b = [False] * 10 + [True] * 2 + [True] * 3
        stat_with, _ = mcnemar_test(a, b, True)
        stat_without, _ = mcnemar_test(a, b, False)
        self.assertAlmostEqual(stat_with, 49 / 12, places=12)
        self.assertAlmostEqual(stat_without, 64 / 12, places=12)

    # 完全一致（b + c = 0）で統計量0.0とp値1.0を返す
    def test_identical_results_return_one(self):
        a = [True, False, True, False]
        b = [True, False, True, False]
        self.assertEqual(mcnemar_test(a, b, True), (0.0, 1.0))
        self.assertEqual(mcnemar_test(a, b, False), (0.0, 1.0))

    # 戻り値は (統計量, p値) のタプルである
    def test_returns_tuple_of_two_floats(self):
        result = mcnemar_test([True, False], [False, True], False)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], float)
        self.assertIsInstance(result[1], float)

    # 長さが違う場合は ValueError
    def test_length_mismatch_raises_value_error(self):
        with self.assertRaises(ValueError):
            mcnemar_test([True, False], [True], False)

    # 空の列は ValueError
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            mcnemar_test([], [], False)

    # bool 以外の要素（整数）は TypeError
    def test_non_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            mcnemar_test([True, 1], [False, True], False)
        with self.assertRaises(TypeError):
            mcnemar_test([True, False], [False, None], False)

    # bool 以外の continuity は TypeError
    def test_non_bool_continuity_raises_type_error(self):
        with self.assertRaises(TypeError):
            mcnemar_test([True], [False], 1)

    # 日本語の別名は英語名と同じ関数を指す
    def test_japanese_alias_is_same_function(self):
        self.assertIs(マクネマー検定, mcnemar_test)


if __name__ == "__main__":
    unittest.main()
