"""jp_pagerank の単体テスト（unittest）。

期待値は、設計書の規則（PageRank の式・ダングリングの均等配分・合計 1）から手計算した値だけを書く。
"""

import unittest

from jp_pagerank import pagerank, rank_nodes
import 日本語


class TestSymmetricCycle(unittest.TestCase):
    """対称な循環グラフの解析解のテスト。"""

    def test_three_cycle_gives_equal_values(self):
        # a→b→c→a の循環は対称なので、全ノードの値は 1/3 になる
        result = pagerank({"a": ["b"], "b": ["c"], "c": ["a"]})
        for name in ("a", "b", "c"):
            self.assertAlmostEqual(result[name], 1 / 3, places=9)

    def test_two_cycle_gives_half_each(self):
        # a と b が互いにリンクする場合は、どちらも 0.5 になる
        result = pagerank({"a": ["b"], "b": ["a"]})
        self.assertAlmostEqual(result["a"], 0.5, places=9)
        self.assertAlmostEqual(result["b"], 0.5, places=9)


class TestDanglingNode(unittest.TestCase):
    """出リンクの無いノード（ダングリング）のテスト。"""

    def test_dangling_closed_form(self):
        # a→b で b が出リンク無し。解析解は a = 1/(2+d)、b = (1+d)/(2+d)
        d = 0.85
        result = pagerank({"a": ["b"], "b": []}, damping=d, max_iter=1000)
        self.assertAlmostEqual(result["a"], 1 / (2 + d), places=6)
        self.assertAlmostEqual(result["b"], (1 + d) / (2 + d), places=6)

    def test_sum_is_one_with_dangling(self):
        # ダングリングがあっても合計は 1 になる
        result = pagerank({"a": ["b", "c"], "b": [], "c": []})
        self.assertAlmostEqual(sum(result.values()), 1.0, places=9)


class TestNodesAndSum(unittest.TestCase):
    """ノードの扱いと合計のテスト。"""

    def test_target_only_node_is_added(self):
        # リンク先にしか現れないノード c も結果に含まれる
        result = pagerank({"a": ["c"]})
        self.assertEqual(set(result), {"a", "c"})

    def test_sum_is_one_for_general_graph(self):
        # 一般的なグラフでも合計は 1 になる
        graph = {"a": ["b", "c"], "b": ["c"], "c": ["a"], "d": ["a", "d"]}
        result = pagerank(graph)
        self.assertAlmostEqual(sum(result.values()), 1.0, places=9)


class TestRankNodes(unittest.TestCase):
    """順位付けのテスト。"""

    def test_sorted_by_value_descending(self):
        # 被リンクの多い c が先頭になる
        ranking = rank_nodes({"a": ["c"], "b": ["c"], "c": ["a"]})
        self.assertEqual(ranking[0][0], "c")
        values = [value for _, value in ranking]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_ties_keep_registration_order(self):
        # 対称な循環では同点になり、登録順（a, b, c）のまま並ぶ
        ranking = rank_nodes({"a": ["b"], "b": ["c"], "c": ["a"]})
        self.assertEqual([name for name, _ in ranking], ["a", "b", "c"])


class TestEmptyGraph(unittest.TestCase):
    """空のグラフのテスト。"""

    def test_pagerank_returns_empty_dict(self):
        # 空のグラフは空の dict を返す
        self.assertEqual(pagerank({}), {})

    def test_rank_nodes_returns_empty_list(self):
        # 空のグラフは空の list を返す
        self.assertEqual(rank_nodes({}), [])


class TestParameterErrors(unittest.TestCase):
    """不正な引数のテスト。"""

    def test_damping_out_of_range_raises_value_error(self):
        # 0 以下、1 以上、NaN は ValueError
        for bad in (0, 1, -0.1, 1.5, float("nan")):
            with self.subTest(damping=bad):
                with self.assertRaises(ValueError):
                    pagerank({"a": ["b"]}, damping=bad)

    def test_damping_bool_or_string_raises_type_error(self):
        # bool や文字列の damping は TypeError
        with self.assertRaises(TypeError):
            pagerank({"a": ["b"]}, damping=True)
        with self.assertRaises(TypeError):
            rank_nodes({"a": ["b"]}, damping="0.85")

    def test_negative_tol_raises_value_error(self):
        # tol が負なら ValueError
        with self.assertRaises(ValueError):
            pagerank({"a": ["b"]}, tol=-1e-3)

    def test_zero_max_iter_raises_value_error(self):
        # max_iter が 0 以下なら ValueError
        with self.assertRaises(ValueError):
            pagerank({"a": ["b"]}, max_iter=0)

    def test_graph_wrong_type_raises_type_error(self):
        # dict 以外、値が list でない、要素が str でない場合は TypeError
        with self.assertRaises(TypeError):
            pagerank([("a", "b")])
        with self.assertRaises(TypeError):
            pagerank({"a": "b"})
        with self.assertRaises(TypeError):
            pagerank({"a": [1]})


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # PageRank と 順位付け は英語名と同じ関数オブジェクト
        self.assertIs(日本語.PageRank, pagerank)
        self.assertIs(日本語.順位付け, rank_nodes)


if __name__ == "__main__":
    unittest.main()
