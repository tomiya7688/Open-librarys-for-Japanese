"""jp_bleu の単体テストです。手計算の例と照合します。"""

import importlib
import math
import unittest

from jp_bleu import bleu


# {
# "責務": { "TestBleu": "bleu 関数の計算結果と例外を検証する" },
# "処理": ["手計算の例と照合する", "完全一致、頭打ち、短さの罰則を確認する", "不正な入力で例外が出ることを確認する"]
# }
class TestBleu(unittest.TestCase):

    # {
    # "責務": { "test_hand_computed_example": "unigram と bigram の手計算の例と照合する" },
    # "処理": ["unigram 精度 3/4、bigram 精度 2/3 から幾何平均 sqrt(1/2) を期待値にする"]
    # }
    def test_hand_computed_example(self):
        # 候補と参照（長さ 4 で罰則なし）
        score = bleu(["a", "b", "c", "d"], [["a", "b", "c", "e"]], 2)
        self.assertAlmostEqual(score, math.sqrt(0.5))

    # {
    # "責務": { "test_identical_gives_one": "完全一致のとき 1.0 になることを確認する" },
    # "処理": ["同じトークン列を候補と参照にして 1.0 を期待する"]
    # }
    def test_identical_gives_one(self):
        tokens = ["猫", "が", "座る", "。"]
        self.assertEqual(bleu(tokens, [tokens], 4), 1.0)

    # {
    # "責務": { "test_clipping_limits_repeated_tokens": "参照の出現数で頭打ちされることを確認する" },
    # "処理": ["候補の the 4 回を参照の 1 回で頭打ちし、精度 1/4 を期待する"]
    # }
    def test_clipping_limits_repeated_tokens(self):
        score = bleu(["the", "the", "the", "the"], [["the", "cat"]], 1)
        self.assertAlmostEqual(score, 0.25)

    # {
    # "責務": { "test_clipping_uses_max_over_references": "複数参照の出現数の最大値で頭打ちすることを確認する" },
    # "処理": ["2 番目の参照の the 2 回を上限にして精度 1 を期待する", "1 番目の参照だけなら精度 1/2 になることを確認する"]
    # }
    def test_clipping_uses_max_over_references(self):
        candidate = ["the", "the"]
        refs = [["the", "cat"], ["the", "the", "x"]]
        self.assertEqual(bleu(candidate, refs, 1), 1.0)
        self.assertAlmostEqual(bleu(candidate, refs[:1], 1), 0.5)

    # {
    # "責務": { "test_brevity_penalty": "候補が参照より短いときの罰則 exp(1 - r/c) を確認する" },
    # "処理": ["候補長 2、参照長 4 から罰則 exp(-1) を期待する", "候補が長いときは罰則が無いことを確認する"]
    # }
    def test_brevity_penalty(self):
        score = bleu(["a", "b"], [["a", "b", "c", "d"]], 1)
        self.assertAlmostEqual(score, math.exp(-1))
        # 候補が参照より長ければ罰則は 1（精度 2/3 がそのままスコアになる）
        self.assertAlmostEqual(bleu(["a", "b", "c"], [["a", "b"]], 1), 2 / 3)

    # {
    # "責務": { "test_no_match_gives_zero": "一致が 0 件のとき 0.0 になることを確認する" },
    # "処理": ["共通のトークンが無い入力で 0.0 を期待する"]
    # }
    def test_no_match_gives_zero(self):
        self.assertEqual(bleu(["a", "b"], [["x", "y"]], 2), 0.0)

    # {
    # "責務": { "test_candidate_shorter_than_n": "候補が n より短いとき 0.0 になることを確認する" },
    # "処理": ["長さ 1 の候補で max_n = 2 にし、bigram が無いため 0.0 を期待する"]
    # }
    def test_candidate_shorter_than_n(self):
        self.assertEqual(bleu(["a"], [["a"]], 2), 0.0)

    # {
    # "責務": { "test_empty_candidate_raises": "空の候補で ValueError になることを確認する" },
    # "処理": ["空の候補を渡して ValueError を期待する"]
    # }
    def test_empty_candidate_raises(self):
        with self.assertRaises(ValueError):
            bleu([], [["a"]], 1)

    # {
    # "責務": { "test_empty_references_raise": "参照が無い、または空の参照で ValueError になることを確認する" },
    # "処理": ["参照リストが空の場合と、空の参照を含む場合に ValueError を期待する"]
    # }
    def test_empty_references_raise(self):
        with self.assertRaises(ValueError):
            bleu(["a"], [], 1)
        with self.assertRaises(ValueError):
            bleu(["a"], [["a"], []], 1)

    # {
    # "責務": { "test_max_n_bool_raises_type_error": "max_n が bool のとき TypeError になることを確認する" },
    # "処理": ["True と False を渡して TypeError を期待する"]
    # }
    def test_max_n_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            bleu(["a"], [["a"]], True)
        with self.assertRaises(TypeError):
            bleu(["a"], [["a"]], False)

    # {
    # "責務": { "test_max_n_non_int_raises_type_error": "max_n が int 以外のとき TypeError になることを確認する" },
    # "処理": ["float の 2.0 を渡して TypeError を期待する"]
    # }
    def test_max_n_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            bleu(["a"], [["a"]], 2.0)

    # {
    # "責務": { "test_max_n_not_positive_raises": "max_n が 0 以下のとき ValueError になることを確認する" },
    # "処理": ["0 と -1 を渡して ValueError を期待する"]
    # }
    def test_max_n_not_positive_raises(self):
        with self.assertRaises(ValueError):
            bleu(["a"], [["a"]], 0)
        with self.assertRaises(ValueError):
            bleu(["a"], [["a"]], -1)

    # {
    # "責務": { "test_japanese_alias_is_same_function": "日本語の別名 BLEU が bleu と同じ関数であることを確認する" },
    # "処理": ["日本語.py を読み込み、BLEU が bleu と同一であることを期待する"]
    # }
    def test_japanese_alias_is_same_function(self):
        module = importlib.import_module("日本語")
        self.assertIs(module.BLEU, bleu)


if __name__ == "__main__":
    unittest.main()
