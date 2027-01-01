"""jp_ndcg の単体テストです。標準ライブラリ unittest のみを使用します。"""

import importlib
import math
import unittest

from jp_ndcg import ndcg_at_k

# 日本語の別名のモジュールを読み込む。ファイル名が日本語のため importlib を使う。
_ja = importlib.import_module("日本語")


# {
#   "責務": "nDCG の計算結果と入力検査の例外を確かめる",
#   "処理": "手計算の例、理想順、全部 0、不正入力、k の例外、日本語の別名を検査する",
#   "引数": "なし（unittest が呼び出す）",
#   "戻り値": "なし（失敗時は unittest が報告する）",
#   "エラー": "検査が外れた場合は AssertionError を送出する",
#   "補足": "期待値は手計算（log2 の値を 4 桁から 6 桁程度で丸めたもの）で書いています。"
# }
class TestNdcgAtK(unittest.TestCase):
    # {
    #   "責務": "手計算の例と照合する",
    #   "処理": "[0, 1] の k=2 は 1/log2(3)、[3, 2, 3, 0, 1, 2] の k=6 は約 0.9608 になることを確かめる",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が外れると AssertionError",
    #   "補足": "[3, 2, 3, 0, 1, 2] の DCG は約 6.8611、理想 DCG は約 7.1410 です。"
    # }
    def test_hand_calculated_examples(self):
        # 関連度 1 が 2 位にある場合、DCG = 1/log2(3)、理想 DCG = 1 である。
        self.assertAlmostEqual(ndcg_at_k([0, 1], 2), 1 / math.log2(3), places=6)
        # 6 件の例の nDCG を手計算の約 0.9608 と照合する。
        self.assertAlmostEqual(ndcg_at_k([3, 2, 3, 0, 1, 2], 6), 0.9608, places=4)

    # {
    #   "責務": "理想順位なら 1.0 になることを確かめる",
    #   "処理": "関連度を降順に並べた列で nDCG を求め、1.0 と照合する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が外れると AssertionError",
    #   "補足": "浮動小数点の誤差は許容します。"
    # }
    def test_ideal_order_gives_one(self):
        self.assertAlmostEqual(ndcg_at_k([3, 2, 1], 3), 1.0, places=12)
        self.assertAlmostEqual(ndcg_at_k([3, 2, 2, 1, 0], 5), 1.0, places=12)

    # {
    #   "責務": "全部 0 の列で 0.0 を返すことを確かめる",
    #   "処理": "理想 DCG が 0 になる入力で 0.0 を返すことを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が外れると AssertionError",
    #   "補足": "0 除算にならないことも併せて確かめます。"
    # }
    def test_all_zero_gives_zero(self):
        self.assertEqual(ndcg_at_k([0, 0, 0], 3), 0.0)
        self.assertEqual(ndcg_at_k([0.0], 1), 0.0)

    # {
    #   "責務": "k が列長を超える場合と k=1 の場合を確かめる",
    #   "処理": "k が列長より大きいときは列全体で計算し、k=1 で先頭だけを使うことを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が外れると AssertionError",
    #   "補足": "k=1 で先頭が 0 の場合は理想 DCG だけが正になるため 0.0 です。"
    # }
    def test_k_larger_than_length_and_k_one(self):
        self.assertAlmostEqual(ndcg_at_k([0, 1], 10), 1 / math.log2(3), places=6)
        self.assertEqual(ndcg_at_k([0, 1], 1), 0.0)

    # {
    #   "責務": "結果が 0 以上 1 以下に収まることを確かめる",
    #   "処理": "いくつかの入力で結果の範囲を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "範囲を外れると AssertionError",
    #   "補足": "なし"
    # }
    def test_result_is_in_range(self):
        for relevances, k in [([1, 0, 1], 3), ([0.5, 2.5, 0.0, 1.25], 4), ([0, 0, 5], 2)]:
            score = ndcg_at_k(relevances, k)
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)

    # {
    #   "責務": "空・負・非有限の関連度で ValueError になることを確かめる",
    #   "処理": "空の列、負の値、無限大、NaN を与えて例外を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ないと AssertionError",
    #   "補足": "なし"
    # }
    def test_invalid_relevances_raise_value_error(self):
        with self.assertRaises(ValueError):
            ndcg_at_k([], 1)
        with self.assertRaises(ValueError):
            ndcg_at_k([-1, 1], 2)
        with self.assertRaises(ValueError):
            ndcg_at_k([float("inf")], 1)
        with self.assertRaises(ValueError):
            ndcg_at_k([float("nan")], 1)

    # {
    #   "責務": "関連度の型が不正な場合に TypeError になることを確かめる",
    #   "処理": "文字列、数値でない要素、bool の要素、反復できない値を与えて例外を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ないと AssertionError",
    #   "補足": "bool は関連度として拒否します。"
    # }
    def test_invalid_relevance_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            ndcg_at_k("abc", 1)
        with self.assertRaises(TypeError):
            ndcg_at_k([None, 1], 2)
        with self.assertRaises(TypeError):
            ndcg_at_k([True, 0], 2)
        with self.assertRaises(TypeError):
            ndcg_at_k(5, 1)

    # {
    #   "責務": "k の不正な値で例外になることを確かめる",
    #   "処理": "bool、0、負数、float を k に与えて TypeError と ValueError を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "例外が出ないと AssertionError",
    #   "補足": "bool は int の一種ですが TypeError にします。"
    # }
    def test_invalid_k_raises(self):
        with self.assertRaises(TypeError):
            ndcg_at_k([1, 0], True)
        with self.assertRaises(TypeError):
            ndcg_at_k([1, 0], 1.0)
        with self.assertRaises(ValueError):
            ndcg_at_k([1, 0], 0)
        with self.assertRaises(ValueError):
            ndcg_at_k([1, 0], -1)

    # {
    #   "責務": "日本語の別名が英語名と同じ関数であることを確かめる",
    #   "処理": "日本語.nDCG が ndcg_at_k と同一であり、同じ結果を返すことを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "エラー": "値が外れると AssertionError",
    #   "補足": "なし"
    # }
    def test_japanese_alias(self):
        self.assertIs(_ja.nDCG, ndcg_at_k)
        self.assertEqual(_ja.nDCG([3, 2, 3, 0, 1, 2], 6), ndcg_at_k([3, 2, 3, 0, 1, 2], 6))


if __name__ == "__main__":
    unittest.main()
