"""jp_heaps_fit の単体テスト（unittest）。

期待値は、設計書の規則（文字数ごとの異なり文字数・両対数の最小二乗法・ValueError）から
手計算できる値か、既知の増え方の列に対する近似の範囲だけを書く。
"""

import math
import unittest

from jp_heaps_fit import heaps_fit, vocabulary_growth
import 日本語


# {
#   "責務": {"_sqrt_growth_text": "V(n) = isqrt(n) となる文字列を作る（既知の増え方の列）"},
#   "処理": [
#     "n が平方数のときは新しい異なり文字を 1 つ追加する",
#     "それ以外の位置は直前の文字を繰り返す",
#     "長さ length の文字列にして返す"
#   ],
#   "引数": {"length": "作る文字列の長さ"},
#   "戻り値": {"text": "異なり文字数が isqrt(n) で増える文字列"},
#   "副作用": {"なし": "引数や外部の状態を変更しない"},
#   "補足": ["新しい文字は CJK 統合漢字の先頭から順に使う"]
# }
def _sqrt_growth_text(length):
    chars = []
    next_code = 0x4E00
    for n in range(1, length + 1):
        # n が平方数なら新しい異なり文字を追加する
        if math.isqrt(n) ** 2 == n:
            chars.append(chr(next_code))
            next_code += 1
        else:
            # それ以外は直前の文字を繰り返す（異なり文字数は増えない）
            chars.append(chars[-1])
    return "".join(chars)


class TestVocabularyGrowth(unittest.TestCase):
    """vocabulary_growth の列の形のテスト。"""

    # {
    #   "責務": {"test_growth_counts_distinct_characters_per_length": "文字を 1 つずつ増やして異なり文字数を数えることを確かめる"},
    #   "処理": ["aab の各接頭辞の異なり文字数を求める", "期待する列と比べる"]
    # }
    def test_growth_counts_distinct_characters_per_length(self):
        # aab は、長さ 1 で 1 種類、長さ 2 で 1 種類、長さ 3 で 2 種類
        self.assertEqual(vocabulary_growth("aab"), [(1, 1), (2, 1), (3, 2)])

    # {
    #   "責務": {"test_growth_of_empty_string_is_empty": "空の文字列の列は空の list になることを確かめる"},
    #   "処理": ["空の文字列を渡す", "空の list と比べる"]
    # }
    def test_growth_of_empty_string_is_empty(self):
        # 文字が無いので列も空になる
        self.assertEqual(vocabulary_growth(""), [])

    # {
    #   "責務": {"test_growth_is_non_decreasing_and_counts_from_one": "n が 1 から連続し、V(n) が減らないことを確かめる"},
    #   "処理": ["日本語の文字列の列を作る", "n の連続性と V(n) の単調性を調べる"]
    # }
    def test_growth_is_non_decreasing_and_counts_from_one(self):
        # 文字数 n は 1 から 1 ずつ増える
        growth = vocabulary_growth("東京都庁と大阪府庁")
        self.assertEqual([n for n, _ in growth], list(range(1, len(growth) + 1)))
        # 異なり文字数は減らない
        values = [v for _, v in growth]
        self.assertEqual(values, sorted(values))


class TestHeapsFitRepetition(unittest.TestCase):
    """同じ文字の繰り返しで β が小さくなることのテスト。"""

    # {
    #   "責務": {"test_two_character_repetition_gives_small_beta": "2 種類の文字の繰り返しでは β が小さくなることを確かめる"},
    #   "処理": ["ab を 500 回繰り返して当てはめる", "β が 0.1 未満であることを確かめる"]
    # }
    def test_two_character_repetition_gives_small_beta(self):
        # 語彙は 2 種類で頭打ちになるため、傾きはほぼ 0 になる
        result = heaps_fit("ab" * 500)
        self.assertLess(result["beta"], 0.1)


class TestHeapsFitKnownGrowth(unittest.TestCase):
    """既知の増え方の列に対して K と β が近い値になることのテスト。"""

    # {
    #   "責務": {"test_sqrt_growth_gives_beta_near_half": "V(n) = isqrt(n) の列で β が 0.5 付近になることを確かめる"},
    #   "処理": ["平方数ごとに新しい文字を置いた 10000 字を当てはめる", "β が 0.5 から 0.05 以内かを確かめる"]
    # }
    def test_sqrt_growth_gives_beta_near_half(self):
        # 既知の増え方は β = 0.5、K = 1 で、推定値はそれに近い
        result = heaps_fit(_sqrt_growth_text(10000))
        self.assertAlmostEqual(result["beta"], 0.5, delta=0.05)

    # {
    #   "責務": {"test_sqrt_growth_gives_k_near_one": "V(n) = isqrt(n) の列で K が 1 付近になることを確かめる"},
    #   "処理": ["平方数ごとに新しい文字を置いた 10000 字を当てはめる", "K が 1 から 0.15 以内かを確かめる"]
    # }
    def test_sqrt_growth_gives_k_near_one(self):
        # K は 1 に近いことを確かめる
        result = heaps_fit(_sqrt_growth_text(10000))
        self.assertAlmostEqual(result["k"], 1.0, delta=0.15)

    # {
    #   "責務": {"test_sqrt_growth_fits_well": "べき乗に近い増え方で決定係数が 1 に近いことを確かめる"},
    #   "処理": ["同じ列を当てはめる", "r2 が 0.99 より大きいかを確かめる"]
    # }
    def test_sqrt_growth_fits_well(self):
        # 両対数で直線に近いので、決定係数は高い
        result = heaps_fit(_sqrt_growth_text(10000))
        self.assertGreater(result["r2"], 0.99)


class TestHeapsFitResultShape(unittest.TestCase):
    """戻り値の dict の形のテスト。"""

    # {
    #   "責務": {"test_result_has_beta_k_r2_keys_as_float": "戻り値が beta・k・r2 を持つ float の dict であることを確かめる"},
    #   "処理": ["日本語の文字列を当てはめる", "キーの集合と値の型と有限性を確かめる"]
    # }
    def test_result_has_beta_k_r2_keys_as_float(self):
        # 戻り値のキーは beta・k・r2 のみ
        result = heaps_fit("東京都庁と大阪府庁")
        self.assertEqual(set(result), {"beta", "k", "r2"})
        # 各値は有限な float
        for key in ("beta", "k", "r2"):
            self.assertIsInstance(result[key], float)
            self.assertTrue(math.isfinite(result[key]))


class TestHeapsFitErrors(unittest.TestCase):
    """不正な引数が例外になることのテスト。"""

    # {
    #   "責務": {"test_empty_string_raises_value_error": "空の文字列で ValueError になることを確かめる"},
    #   "処理": ["空の文字列を当てはめる", "ValueError が送出されることを確かめる"]
    # }
    def test_empty_string_raises_value_error(self):
        # 異なり文字数が 0 なので ValueError
        with self.assertRaises(ValueError):
            heaps_fit("")

    # {
    #   "責務": {"test_single_distinct_character_raises_value_error": "異なり文字数が 1 のとき ValueError になることを確かめる"},
    #   "処理": ["同じ 1 文字を繰り返して当てはめる", "ValueError が送出されることを確かめる"]
    # }
    def test_single_distinct_character_raises_value_error(self):
        # 異なり文字数が 1 なので直線の当てはめができず ValueError
        with self.assertRaises(ValueError):
            heaps_fit("aaaa")

    # {
    #   "責務": {"test_non_str_raises_type_error": "str 以外の引数で TypeError になることを確かめる"},
    #   "処理": ["None・整数・bytes を順に当てはめる", "TypeError が送出されることを確かめる"]
    # }
    def test_non_str_raises_type_error(self):
        for bad in (None, 1, "東京".encode("utf-8")):
            with self.subTest(text=bad):
                with self.assertRaises(TypeError):
                    heaps_fit(bad)

    # {
    #   "責務": {"test_vocabulary_growth_non_str_raises_type_error": "vocabulary_growth も str 以外で TypeError になることを確かめる"},
    #   "処理": ["整数を渡す", "TypeError が送出されることを確かめる"]
    # }
    def test_vocabulary_growth_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            vocabulary_growth(123)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    # {
    #   "責務": {"test_aliases_are_same_function_objects": "日本語の別名が英語名と同じ関数オブジェクトを指すことを確かめる"},
    #   "処理": ["ヒープス当てはめと語彙の増え方を英語名と比べる"]
    # }
    def test_aliases_are_same_function_objects(self):
        # 別名は英語名と同一の関数オブジェクト
        self.assertIs(日本語.ヒープス当てはめ, heaps_fit)
        self.assertIs(日本語.語彙の増え方, vocabulary_growth)


if __name__ == "__main__":
    unittest.main()
