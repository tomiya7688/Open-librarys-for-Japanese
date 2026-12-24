# 標準ライブラリの unittest と math のみを使う
import math
import os
import sys
import unittest

# パッケージの親ディレクトリを先頭に入れ、jp_hits をパッケージとして読み込む
_PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

from jp_hits import hits  # noqa: E402
from jp_hits.日本語 import HITS  # noqa: E402


# {
#   "責務": { "JpHitsTest": "hits の手計算との照合と、入力の検証を確認する" },
#   "処理": [
#     "小さなグラフの 1 反復と 2 反復の結果を手計算の値と照合する",
#     "対称な 2 点が同じ得点になることを確認する",
#     "空の辺で空の辞書の組が返ることを確認する",
#     "不正な iterations で TypeError と ValueError が送出されることを確認する",
#     "日本語の別名 HITS が hits と同じ関数であることを確認する"
#   ]
# }
class JpHitsTest(unittest.TestCase):
    # 小さなグラフの辺: a→b, a→c, b→c
    EDGES = [("a", "b"), ("a", "c"), ("b", "c")]

    # {
    #   "責務": { "test_one_iteration_matches_hand_calculation": "1 反復の結果を手計算の値と照合する" },
    #   "処理": [
    #     "初期値 1 から authority を求め、hub を求めて正規化する",
    #     "手計算の値 hub=(3/√13, 2/√13, 0)、authority=(0, 1/√5, 2/√5) と比べる"
    #   ]
    # }
    def test_one_iteration_matches_hand_calculation(self):
        hub, authority = hits(self.EDGES, 1)
        # 手計算: 生の authority は (0, 1, 2)、生の hub は (3, 2, 0)
        self.assertAlmostEqual(hub["a"], 3 / math.sqrt(13))
        self.assertAlmostEqual(hub["b"], 2 / math.sqrt(13))
        self.assertAlmostEqual(hub["c"], 0.0)
        self.assertAlmostEqual(authority["a"], 0.0)
        self.assertAlmostEqual(authority["b"], 1 / math.sqrt(5))
        self.assertAlmostEqual(authority["c"], 2 / math.sqrt(5))

    # {
    #   "責務": { "test_two_iterations_matches_hand_calculation": "2 反復の結果を手計算の値と照合する" },
    #   "処理": [
    #     "1 反復後の値から 2 反復目の生の値 hub=(8, 5, 0)/√13、authority=(0, 3, 5)/√13 を導く",
    #     "正規化後の値 hub=(8/√89, 5/√89, 0)、authority=(0, 3/√34, 5/√34) と比べる"
    #   ]
    # }
    def test_two_iterations_matches_hand_calculation(self):
        hub, authority = hits(self.EDGES, 2)
        self.assertAlmostEqual(hub["a"], 8 / math.sqrt(89))
        self.assertAlmostEqual(hub["b"], 5 / math.sqrt(89))
        self.assertAlmostEqual(hub["c"], 0.0)
        self.assertAlmostEqual(authority["a"], 0.0)
        self.assertAlmostEqual(authority["b"], 3 / math.sqrt(34))
        self.assertAlmostEqual(authority["c"], 5 / math.sqrt(34))

    # {
    #   "責務": { "test_result_is_l2_normalized": "返された hub と authority の L2 ノルムが 1 になることを確認する" },
    #   "処理": [
    #     "複数の反復回数で二乗和を求める",
    #     "どちらの辞書も二乗和が 1 に近いことを確認する"
    #   ]
    # }
    def test_result_is_l2_normalized(self):
        for iterations in (1, 2, 5):
            hub, authority = hits(self.EDGES, iterations)
            self.assertAlmostEqual(sum(v * v for v in hub.values()), 1.0)
            self.assertAlmostEqual(sum(v * v for v in authority.values()), 1.0)

    # {
    #   "責務": { "test_symmetric_pair_has_equal_scores": "対称な 2 点が同じ hub と authority を持つことを確認する" },
    #   "処理": [
    #     "a→b と b→a の循環グラフで hits を実行する",
    #     "a と b の hub が等しいことを確認する",
    #     "a と b の authority が等しいことを確認する"
    #   ]
    # }
    def test_symmetric_pair_has_equal_scores(self):
        hub, authority = hits([("a", "b"), ("b", "a")], 3)
        self.assertAlmostEqual(hub["a"], hub["b"])
        self.assertAlmostEqual(authority["a"], authority["b"])
        self.assertAlmostEqual(hub["a"], 1 / math.sqrt(2))

    # {
    #   "責務": { "test_empty_edges_return_empty_dicts": "辺が無いとき空の辞書の組を返すことを確認する" },
    #   "処理": [
    #     "空のリストと空のジェネレータを渡す",
    #     "どちらも ({}, {}) になることを確認する"
    #   ]
    # }
    def test_empty_edges_return_empty_dicts(self):
        self.assertEqual(hits([], 3), ({}, {}))
        self.assertEqual(hits(iter([]), 1), ({}, {}))

    # {
    #   "責務": { "test_invalid_iterations_raise": "不正な iterations で正しい例外が送出されることを確認する" },
    #   "処理": [
    #     "bool、float、文字列は TypeError になることを確認する",
    #     "0 と負の値は ValueError になることを確認する"
    #   ]
    # }
    def test_invalid_iterations_raise(self):
        for bad in (True, False, 1.0, "2", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    hits(self.EDGES, bad)
        for bad in (0, -1):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    hits(self.EDGES, bad)

    # {
    #   "責務": { "test_japanese_alias_is_same_function": "日本語の別名 HITS が hits と同じ関数であることを確認する" },
    #   "処理": [
    #     "HITS と hits が同一オブジェクトであることを確認する",
    #     "HITS で求めた結果が hits と一致することを確認する"
    #   ]
    # }
    def test_japanese_alias_is_same_function(self):
        self.assertIs(HITS, hits)
        self.assertEqual(HITS(self.EDGES, 2), hits(self.EDGES, 2))


# {
#   "責務": { "実行入口": "このファイルを直接実行したときに unittest を起動する" },
#   "処理": ["unittest.main を詳細表示で起動する"]
# }
if __name__ == "__main__":
    unittest.main(verbosity=2)
