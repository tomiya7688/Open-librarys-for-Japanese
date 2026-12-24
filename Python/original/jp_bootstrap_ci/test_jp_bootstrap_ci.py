# {
#   "責務": {
#     "TestBootstrapCi": "bootstrap_ci の再現性、区間の範囲、引数検査の例外を確かめる"
#   },
#   "処理": [
#     "同じ seed で同じ区間になることを確かめる",
#     "平均の区間が標本の範囲に収まることを確かめる",
#     "不正な引数で指定の例外が出ることを確かめる",
#     "線形補間のパーセンタイルを確かめる"
#   ],
#   "補足": [
#     "標準ライブラリの unittest のみを使う"
#   ]
# }
import unittest

from jp_bootstrap_ci import bootstrap_ci
from jp_bootstrap_ci import _percentile
from 日本語 import ブートストラップ信頼区間


# {
#   "責務": {
#     "TestBootstrapCi": "bootstrap_ci の振る舞いを検証するテストケースを束ねる"
#   },
#   "処理": [
#     "再現性・区間の範囲・引数検査・別名・パーセンタイルの各テストを実行する"
#   ]
# }
class TestBootstrapCi(unittest.TestCase):
    # 共通の標本（整数 1 から 10）
    SAMPLE = list(range(1, 11))

    # {
    #   "責務": {
    #     "test_same_seed_is_reproducible": "同じ seed で同じ区間が得られることを確かめる"
    #   },
    #   "処理": [
    #     "同じ引数で 2 回呼ぶ",
    #     "2 回の結果が等しいことを検査する"
    #   ]
    # }
    def test_same_seed_is_reproducible(self):
        # 1 回目の結果
        first = bootstrap_ci(self.SAMPLE, lambda xs: sum(xs) / len(xs), 500, 0.95, 42)
        # 2 回目の結果（同じ seed）
        second = bootstrap_ci(self.SAMPLE, lambda xs: sum(xs) / len(xs), 500, 0.95, 42)
        self.assertEqual(first, second)

    # {
    #   "責務": {
    #     "test_mean_interval_within_sample_range": "平均の区間が標本の最小値と最大値の間に収まることを確かめる"
    #   },
    #   "処理": [
    #     "平均の区間を求める",
    #     "下限と上限が標本の範囲内にあることを検査する",
    #     "下限が上限以下であることを検査する"
    #   ]
    # }
    def test_mean_interval_within_sample_range(self):
        # 平均の信頼区間
        lower, upper = bootstrap_ci(self.SAMPLE, lambda xs: sum(xs) / len(xs), 1000, 0.9, 7)
        self.assertGreaterEqual(lower, min(self.SAMPLE))
        self.assertLessEqual(upper, max(self.SAMPLE))
        self.assertLessEqual(lower, upper)

    # {
    #   "責務": {
    #     "test_empty_values_raises_value_error": "空の標本で ValueError になることを確かめる"
    #   },
    #   "処理": [
    #     "空の列で bootstrap_ci を呼ぶ",
    #     "ValueError が出ることを検査する"
    #   ]
    # }
    def test_empty_values_raises_value_error(self):
        with self.assertRaises(ValueError):
            bootstrap_ci([], lambda xs: sum(xs), 10, 0.95, 1)

    # {
    #   "責務": {
    #     "test_non_positive_n_resamples_raises_value_error": "n_resamples が 0 以下で ValueError になることを確かめる"
    #   },
    #   "処理": [
    #     "n_resamples に 0 と負数を与える",
    #     "ValueError が出ることを検査する"
    #   ]
    # }
    def test_non_positive_n_resamples_raises_value_error(self):
        for n in (0, -1):
            with self.subTest(n_resamples=n):
                with self.assertRaises(ValueError):
                    bootstrap_ci(self.SAMPLE, lambda xs: sum(xs), n, 0.95, 1)

    # {
    #   "責務": {
    #     "test_invalid_confidence_raises_value_error": "confidence が 0 以下または 1 以上で ValueError になることを確かめる"
    #   },
    #   "処理": [
    #     "confidence に 0、1、負数、1 を超える値を与える",
    #     "ValueError が出ることを検査する"
    #   ]
    # }
    def test_invalid_confidence_raises_value_error(self):
        for c in (0.0, 1.0, -0.1, 1.5):
            with self.subTest(confidence=c):
                with self.assertRaises(ValueError):
                    bootstrap_ci(self.SAMPLE, lambda xs: sum(xs), 10, c, 1)

    # {
    #   "責務": {
    #     "test_non_callable_statistic_raises_type_error": "statistic が呼び出し不可のとき TypeError になることを確かめる"
    #   },
    #   "処理": [
    #     "呼び出し不可の値を statistic に与える",
    #     "TypeError が出ることを検査する"
    #   ]
    # }
    def test_non_callable_statistic_raises_type_error(self):
        with self.assertRaises(TypeError):
            bootstrap_ci(self.SAMPLE, 3.14, 10, 0.95, 1)

    # {
    #   "責務": {
    #     "test_wrong_types_raise_type_error": "n_resamples・seed・confidence の型が不正なとき TypeError になることを確かめる"
    #   },
    #   "処理": [
    #     "n_resamples・seed・confidence に不正な型を与える",
    #     "TypeError が出ることを検査する"
    #   ]
    # }
    def test_wrong_types_raise_type_error(self):
        mean = lambda xs: sum(xs) / len(xs)
        with self.assertRaises(TypeError):
            bootstrap_ci(self.SAMPLE, mean, 2.0, 0.95, 1)
        with self.assertRaises(TypeError):
            bootstrap_ci(self.SAMPLE, mean, 10, 0.95, "1")
        with self.assertRaises(TypeError):
            bootstrap_ci(self.SAMPLE, mean, 10, "0.95", 1)

    # {
    #   "責務": {
    #     "test_japanese_alias_is_same_function": "日本語の別名が英語名と同じ関数を指すことを確かめる"
    #   },
    #   "処理": [
    #     "別名と英語名が同じオブジェクトであることを検査する"
    #   ]
    # }
    def test_japanese_alias_is_same_function(self):
        self.assertIs(ブートストラップ信頼区間, bootstrap_ci)

    # {
    #   "責務": {
    #     "test_percentile_linear_interpolation": "パーセンタイルが線形補間で求まり、端点が両端の値になることを確かめる"
    #   },
    #   "処理": [
    #     "中央値を求める",
    #     "端点を求める",
    #     "期待値と比べる"
    #   ]
    # }
    def test_percentile_linear_interpolation(self):
        data = [1, 2, 3, 4]
        self.assertEqual(_percentile(data, 0.0), 1)
        self.assertEqual(_percentile(data, 1.0), 4)
        self.assertAlmostEqual(_percentile(data, 0.5), 2.5)
        self.assertAlmostEqual(_percentile(data, 1 / 3), 2.0)


if __name__ == "__main__":
    unittest.main()
