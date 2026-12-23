"""jp_kmeans の単体テスト（unittest）。

期待値は、設計書の規則（k の範囲・同じ seed での再現性・空クラスタの扱い・二乗和の定義）から導いた性質だけを書く。
クラスタ番号そのものは実装の都合で決まるため、同じ組に入ったかどうかで確かめる。
"""

import math
import unittest

from jp_kmeans import _build_vectors, inertia, kmeans
import 日本語

# 話題が 2 つに分かれた文書群（東京の話題が 0〜2、料理の話題が 3〜5）。
# 各話題は同じ語を繰り返し、2 つの話題は共通の文字を持たない
TWO_TOPIC_DOCS = [
    "東京都庁 東京駅 東京タワー",
    "東京駅 東京湾 東京都庁",
    "東京タワー 東京湾 東京駅",
    "料理教室 料理レシピ 料理作り方",
    "料理作り方 料理教室 料理本",
    "料理レシピ 料理本 料理教室",
]


def _best_labels(documents, k, seeds=range(10)):
    # k-means は初期値により局所解に落ちるため、seed を変えて二乗和が最小の結果を選ぶ（テスト用の補助）
    results = [kmeans(documents, k, seed=seed) for seed in seeds]
    return min(results, key=lambda labels: inertia(documents, labels, k))


class TestTwoTopics(unittest.TestCase):
    """話題がはっきり分かれた文書群が、2 つに分かれることのテスト。"""

    def test_topics_are_separated_by_best_seed(self):
        # seed を変えた中で二乗和が最小の結果は、東京の話題の 3 件と料理の話題の 3 件に分かれる
        labels = _best_labels(TWO_TOPIC_DOCS, 2)
        self.assertEqual(len(labels), len(TWO_TOPIC_DOCS))
        self.assertEqual(labels[0], labels[1])
        self.assertEqual(labels[1], labels[2])
        self.assertEqual(labels[3], labels[4])
        self.assertEqual(labels[4], labels[5])
        self.assertNotEqual(labels[0], labels[3])


class TestReproducibility(unittest.TestCase):
    """同じ seed で同じ結果になることのテスト。"""

    def test_same_seed_gives_same_labels(self):
        # 同じ入力と同じ seed なら、何度呼んでも同じ結果になる
        first = kmeans(TWO_TOPIC_DOCS, 2, seed=3)
        second = kmeans(TWO_TOPIC_DOCS, 2, seed=3)
        self.assertEqual(first, second)


class TestLabelRange(unittest.TestCase):
    """クラスタ番号の範囲と特別な場合のテスト。"""

    def test_labels_are_zero_based_ints_below_k(self):
        # 返す番号は 0 以上 k 未満の int である
        labels = kmeans(TWO_TOPIC_DOCS, 2)
        for label in labels:
            self.assertIsInstance(label, int)
            self.assertIn(label, (0, 1))

    def test_k_equal_to_document_count_gives_distinct_labels(self):
        # 互いに共通の 2-gram が無い文書は、k が文書数と同じなら 1 件ずつ別のクラスタになる
        docs = ["東京", "大阪", "京都"]
        labels = kmeans(docs, 3)
        self.assertEqual(sorted(labels), [0, 1, 2])

    def test_identical_documents_end_with_empty_cluster_repaired(self):
        # 全文書が同じ内容でも、空クラスタを修復して終了し、番号は範囲内に収まる
        docs = ["東京都庁", "東京都庁", "東京都庁"]
        labels = kmeans(docs, 2)
        self.assertEqual(len(labels), 3)
        for label in labels:
            self.assertIn(label, (0, 1))


class TestInvalidArguments(unittest.TestCase):
    """不正な引数の例外のテスト。"""

    def test_k_below_one_raises_value_error(self):
        # k が 1 未満は ValueError
        with self.assertRaises(ValueError):
            kmeans(TWO_TOPIC_DOCS, 0)
        with self.assertRaises(ValueError):
            kmeans(TWO_TOPIC_DOCS, -1)

    def test_k_above_document_count_raises_value_error(self):
        # k が文書数より大きいと ValueError
        with self.assertRaises(ValueError):
            kmeans(TWO_TOPIC_DOCS, len(TWO_TOPIC_DOCS) + 1)

    def test_empty_documents_raise_value_error(self):
        # 文書が 0 件では、どの k も文書数より大きいので ValueError
        with self.assertRaises(ValueError):
            kmeans([], 1)

    def test_n_and_max_iter_below_one_raise_value_error(self):
        # n と max_iter は 1 以上
        with self.assertRaises(ValueError):
            kmeans(TWO_TOPIC_DOCS, 2, n=0)
        with self.assertRaises(ValueError):
            kmeans(TWO_TOPIC_DOCS, 2, max_iter=0)

    def test_wrong_types_raise_type_error(self):
        # 型が違う引数は TypeError（bool は int として扱わない）
        with self.assertRaises(TypeError):
            kmeans(tuple(TWO_TOPIC_DOCS), 2)
        with self.assertRaises(TypeError):
            kmeans([1, 2, 3], 2)
        with self.assertRaises(TypeError):
            kmeans(TWO_TOPIC_DOCS, True)
        with self.assertRaises(TypeError):
            kmeans(TWO_TOPIC_DOCS, 2.0)
        with self.assertRaises(TypeError):
            kmeans(TWO_TOPIC_DOCS, "2")
        with self.assertRaises(TypeError):
            kmeans(TWO_TOPIC_DOCS, 2, seed=1.5)
        with self.assertRaises(TypeError):
            kmeans(TWO_TOPIC_DOCS, 2, n=True)


class TestInertia(unittest.TestCase):
    """クラスタ内の二乗和のテスト。"""

    def test_good_partition_is_smaller_than_single_cluster(self):
        # 話題で分けた組の二乗和は、全部を 1 組にしたときより小さい
        good = _best_labels(TWO_TOPIC_DOCS, 2)
        self.assertLess(inertia(TWO_TOPIC_DOCS, good, 2), inertia(TWO_TOPIC_DOCS, [0] * 6, 1))

    def test_identical_documents_in_same_cluster_give_zero(self):
        # 同じ内容の文書だけが同じ組なら、中心との距離は 0 になる
        docs = ["東京都庁", "東京都庁", "料理のレシピ本"]
        self.assertAlmostEqual(inertia(docs, [0, 0, 1], 2), 0.0)

    def test_returns_float_and_non_negative(self):
        # 戻り値は 0 以上の float
        value = inertia(TWO_TOPIC_DOCS, kmeans(TWO_TOPIC_DOCS, 2), 2)
        self.assertIsInstance(value, float)
        self.assertGreaterEqual(value, 0.0)

    def test_labels_length_mismatch_raises_value_error(self):
        # labels の長さが documents と違うと ValueError
        with self.assertRaises(ValueError):
            inertia(TWO_TOPIC_DOCS, [0, 1], 2)

    def test_label_out_of_range_raises_value_error(self):
        # labels の値は 0 以上 k 未満
        with self.assertRaises(ValueError):
            inertia(["東京", "大阪"], [0, 2], 2)
        with self.assertRaises(ValueError):
            inertia(["東京", "大阪"], [-1, 0], 2)

    def test_bad_label_types_raise_type_error(self):
        # labels は list で、要素は int（bool を含まない）
        with self.assertRaises(TypeError):
            inertia(["東京", "大阪"], (0, 1), 2)
        with self.assertRaises(TypeError):
            inertia(["東京", "大阪"], [0, "1"], 2)
        with self.assertRaises(TypeError):
            inertia(["東京", "大阪"], [0, True], 2)


class TestVectors(unittest.TestCase):
    """TF-IDF ベクトルの性質のテスト。"""

    def test_nonempty_vectors_are_unit_length(self):
        # 2-gram を持つ文書のベクトルは L2 ノルムが 1
        vectors = _build_vectors(TWO_TOPIC_DOCS, 2)
        for vector in vectors:
            self.assertAlmostEqual(math.sqrt(sum(v * v for v in vector)), 1.0)

    def test_short_document_gives_zero_vector(self):
        # n 文字より短い文書は、すべての成分が 0 の零ベクトル
        vectors = _build_vectors(["東", "東京都庁"], 2)
        self.assertEqual(vectors[0], [0.0] * len(vectors[1]))


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_are_same_function_objects(self):
        # クラスタ分け と クラスタ内二乗和 は英語名と同じ関数オブジェクト
        self.assertIs(日本語.クラスタ分け, kmeans)
        self.assertIs(日本語.クラスタ内二乗和, inertia)


if __name__ == "__main__":
    unittest.main()
