# {
#   "責務": { "TestPpmi": "ppmi と pmi の計算結果、入力の検証、日本語の別名を確認する" },
#   "処理": [
#     "手計算の小さな例と照合する",
#     "PPMI が 0 以上であることを確認する",
#     "空入力で ValueError になることを確認する",
#     "同じ語の対を通常の対として扱うことを確認する"
#   ]
# }
import math
import unittest

from jp_ppmi import ppmi, pmi


class TestPpmi(unittest.TestCase):
    # {
    #   "責務": { "TestPpmi": "jp_ppmi の公開関数の振る舞いを検証する" },
    #   "処理": ["小さな入力で手計算の値と比較する", "例外と値の範囲を確認する"]
    # }

    def setUp(self):
        # {
        #   "責務": { "setUp": "各テストで使う手計算用の入力を用意する" },
        #   "処理": ["共通の対の列を self.pairs に保存する"],
        #   "副作用": { "self.pairs": "テストごとに入力の対の列を設定する" }
        # }
        # 手計算の例: N=4、count(a)=2、count(b)=2、count(x)=3、count(y)=1
        # 対の出現数は (a,x)=1、(a,y)=1、(b,x)=2
        self.pairs = [("a", "x"), ("a", "y"), ("b", "x"), ("b", "x")]

    def test_pmi_hand_calculated_values(self):
        # {
        #   "責務": { "test_pmi_hand_calculated_values": "pmi の値が手計算と一致することを確認する" },
        #   "処理": ["pmi を実行する", "各組の値を log の手計算値と比較する"]
        # }
        result = pmi(self.pairs)
        # (a,y): log((1/4) / ((2/4)(1/4))) = log 2
        self.assertAlmostEqual(result[("a", "y")], math.log(2))
        # (b,x): log((2/4) / ((2/4)(3/4))) = log(4/3)
        self.assertAlmostEqual(result[("b", "x")], math.log(4 / 3))
        # (a,x): log((1/4) / ((2/4)(3/4))) = log(2/3)、負の値になる
        self.assertAlmostEqual(result[("a", "x")], math.log(2 / 3))

    def test_ppmi_hand_calculated_values(self):
        # {
        #   "責務": { "test_ppmi_hand_calculated_values": "ppmi の値が手計算と一致することを確認する" },
        #   "処理": ["ppmi を実行する", "正の値はそのまま、負の値は 0 になることを確認する"]
        # }
        result = ppmi(self.pairs)
        self.assertAlmostEqual(result[("a", "y")], math.log(2))
        self.assertAlmostEqual(result[("b", "x")], math.log(4 / 3))
        # 負の相互情報量は 0 になる
        self.assertEqual(result[("a", "x")], 0.0)

    def test_ppmi_is_never_negative(self):
        # {
        #   "責務": { "test_ppmi_is_never_negative": "PPMI の全ての値が 0 以上であることを確認する" },
        #   "処理": ["負の PMI を含む入力で ppmi を実行する", "全ての値が 0 以上であることを確認する"]
        # }
        # 出現が多い対は PMI が負になるため、0 への置換を確認できる
        pairs = [("a", "x"), ("a", "x"), ("a", "y"), ("b", "x")]
        self.assertTrue(any(value < 0 for value in pmi(pairs).values()))
        for value in ppmi(pairs).values():
            self.assertGreaterEqual(value, 0.0)

    def test_zero_count_pairs_are_not_included(self):
        # {
        #   "責務": { "test_zero_count_pairs_are_not_included": "出現が 0 の組が結果に含まれないことを確認する" },
        #   "処理": ["入力にない組を結果から探す", "キーに含まれないことを確認する"]
        # }
        result = ppmi(self.pairs)
        self.assertNotIn(("b", "y"), result)
        self.assertNotIn(("y", "x"), result)
        self.assertEqual(set(result), {("a", "x"), ("a", "y"), ("b", "x")})

    def test_empty_input_raises_value_error(self):
        # {
        #   "責務": { "test_empty_input_raises_value_error": "空入力で ValueError になることを確認する" },
        #   "処理": ["空のリストと空の反復子で ppmi と pmi を実行する", "ValueError を確認する"]
        # }
        with self.assertRaises(ValueError):
            ppmi([])
        with self.assertRaises(ValueError):
            pmi([])
        with self.assertRaises(ValueError):
            ppmi(iter([]))

    def test_same_word_pair(self):
        # {
        #   "責務": { "test_same_word_pair": "同じ語の対を通常の対として扱うことを確認する" },
        #   "処理": ["(a, a) だけの入力で pmi を実行する", "p(a,a) = p(a) = p(a) = 1 なので値が 0 になることを確認する"]
        # }
        result = pmi([("a", "a"), ("a", "a")])
        self.assertEqual(set(result), {("a", "a")})
        self.assertAlmostEqual(result[("a", "a")], 0.0)
        self.assertEqual(ppmi([("a", "a")])[("a", "a")], 0.0)

    def test_accepts_iterable_generator(self):
        # {
        #   "責務": { "test_accepts_iterable_generator": "反復可能な入力を受け付けることを確認する" },
        #   "処理": ["ジェネレータを渡して結果がリストと同じになることを確認する"]
        # }
        generated = ((word, context) for word, context in self.pairs)
        self.assertEqual(ppmi(generated), ppmi(self.pairs))

    def test_japanese_aliases(self):
        # {
        #   "責務": { "test_japanese_aliases": "日本語の別名が英語名と同じ関数であることを確認する" },
        #   "処理": ["日本語モジュールの別名を読み込む", "結果が英語名と一致することを確認する"]
        # }
        from 日本語 import 正の相互情報量, 相互情報量

        self.assertEqual(正の相互情報量(self.pairs), ppmi(self.pairs))
        self.assertEqual(相互情報量(self.pairs), pmi(self.pairs))
        with self.assertRaises(ValueError):
            正の相互情報量([])


if __name__ == "__main__":
    unittest.main()
