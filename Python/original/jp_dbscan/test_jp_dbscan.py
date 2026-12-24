# jp_dbscan の単体テスト。標準ライブラリの unittest のみを使う。
# 実行: python3 -I -m unittest discover -s Python/original/jp_dbscan -p "test_*.py" -v

import unittest

from jp_dbscan import dbscan, jaccard_distance
import 日本語


# {
#   "責務": { "TestJaccardDistance": "jaccard_distance の距離の値と引数の例外を検証する" },
#   "処理": ["同じ文字列、空、共通なし、部分的な共通の各ケースを確かめる", "型と n の例外を確かめる"]
# }
class TestJaccardDistance(unittest.TestCase):

    # {
    #   "責務": { "test_identical_is_zero": "同じ文字列の距離が 0.0 になることを確かめる" },
    #   "処理": ["同じ文字列を比べ、0.0 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_identical_is_zero(self):
        self.assertEqual(jaccard_distance("東京都千代田区", "東京都千代田区"), 0.0)

    # {
    #   "責務": { "test_both_empty_is_zero": "両方が空の文字列の距離が 0.0 になることを確かめる" },
    #   "処理": ["両方空文字で比べ、0.0 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_both_empty_is_zero(self):
        self.assertEqual(jaccard_distance("", ""), 0.0)

    # {
    #   "責務": { "test_no_common_is_one": "共通の n-gram が無い場合の距離が 1.0 になることを確かめる" },
    #   "処理": ["共通の文字が無い 2 文字列を比べ、1.0 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_no_common_is_one(self):
        self.assertEqual(jaccard_distance("abc", "xyz"), 1.0)

    # {
    #   "責務": { "test_partial_overlap": "一部が共通の場合に 1 - 共通 / 和 の値になることを確かめる" },
    #   "処理": ["abc と abd の 2-gram は {ab, bc} と {ab, bd} なので、1 - 1/3 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_partial_overlap(self):
        self.assertAlmostEqual(jaccard_distance("abc", "abd"), 1 - 1 / 3)

    # {
    #   "責務": { "test_short_strings": "n より短い文字列が全体を 1 要素として比べられることを確かめる" },
    #   "処理": ["同じ 1 文字は 0.0、違う 1 文字は 1.0 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_short_strings(self):
        self.assertEqual(jaccard_distance("a", "a"), 0.0)
        self.assertEqual(jaccard_distance("a", "b"), 1.0)

    # {
    #   "責務": { "test_n_changes_grams": "n を変えると n-gram の長さが変わることを確かめる" },
    #   "処理": ["n=1 では abc と abd の距離が 1 - 2/4 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_n_changes_grams(self):
        self.assertAlmostEqual(jaccard_distance("abc", "abd", n=1), 1 - 2 / 4)

    # {
    #   "責務": { "test_type_errors": "str 以外と n の型の誤りが TypeError になることを確かめる" },
    #   "処理": ["str でない引数、bool の n を渡して TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            jaccard_distance(1, "a")
        with self.assertRaises(TypeError):
            jaccard_distance("a", None)
        with self.assertRaises(TypeError):
            jaccard_distance("a", "b", n=True)

    # {
    #   "責務": { "test_n_below_one": "n が 1 未満で ValueError になることを確かめる" },
    #   "処理": ["n=0 で ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_n_below_one(self):
        with self.assertRaises(ValueError):
            jaccard_distance("a", "b", n=0)


# {
#   "責務": { "TestDbscan": "dbscan の群分け、決定性、引数の例外を検証する" },
#   "処理": ["似た文書の群と雑音、群番号の振り方、境界点、引数の例外を確かめる"]
# }
class TestDbscan(unittest.TestCase):

    # {
    #   "責務": { "_sample_docs": "テストで使う、同じ町名の 3 文書と無関係な 2 文書を返す" },
    #   "処理": ["同じ地名の文書と、話題の違う文書を並べて返す"],
    #   "引数": {},
    #   "戻り値": ["文書のリスト"]
    # }
    def _sample_docs(self):
        return [
            "東京都千代田区丸の内",
            "東京都千代田区大手町",
            "東京都千代田区内幸町",
            "明日は晴れるでしょう",
            "週末は雨の予報です",
        ]

    # {
    #   "責務": { "test_similar_same_cluster": "似た文書が同じ群になり、無関係な文書が雑音になることを確かめる" },
    #   "処理": ["サンプル文書を eps=0.8、min_pts=2 で分け、群 0 と雑音 -1 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_similar_same_cluster(self):
        labels = dbscan(self._sample_docs(), eps=0.8, min_pts=2)
        self.assertEqual(labels, [0, 0, 0, -1, -1])

    # {
    #   "責務": { "test_eps_too_small_all_noise": "eps が小さすぎると全文書が雑音になることを確かめる" },
    #   "処理": ["eps=0.4 で分け、全件が -1 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_eps_too_small_all_noise(self):
        labels = dbscan(self._sample_docs(), eps=0.4, min_pts=2)
        self.assertEqual(labels, [-1, -1, -1, -1, -1])

    # {
    #   "責務": { "test_deterministic": "同じ入力を 2 回渡して同じ群番号になることを確かめる" },
    #   "処理": ["同じ入力で dbscan を 2 回呼び、結果を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_deterministic(self):
        docs = self._sample_docs()
        self.assertEqual(dbscan(docs, eps=0.8), dbscan(docs, eps=0.8))

    # {
    #   "責務": { "test_numbering_from_first_found": "群番号が最初に見つかった順に 0 から振られることを確かめる" },
    #   "処理": ["先頭に別の群の文書を置き、その群が 0、後の群が 1 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_numbering_from_first_found(self):
        docs = [
            "大阪府大阪市北区梅田",
            "大阪府大阪市北区中崎",
            "東京都千代田区丸の内",
            "東京都千代田区大手町",
        ]
        labels = dbscan(docs, eps=0.8, min_pts=2)
        self.assertEqual(labels, [0, 0, 1, 1])

    # {
    #   "責務": { "test_min_pts_counts_self": "min_pts が自分自身を数えることを確かめる" },
    #   "処理": ["1 件だけで min_pts=1 は群 0、min_pts=2 は雑音になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_min_pts_counts_self(self):
        self.assertEqual(dbscan(["abc"], min_pts=1), [0])
        self.assertEqual(dbscan(["abc"], min_pts=2), [-1])

    # {
    #   "責務": { "test_border_point_joins_first_cluster": "境界点が最初に到達した群に属することを確かめる" },
    #   "処理": ["核点と境界点を含む文書を分け、境界点が群 0 に入ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_border_point_joins_first_cluster(self):
        docs = ["abcd", "abce", "abcf", "xabcd"]
        labels = dbscan(docs, eps=0.5, min_pts=3)
        self.assertEqual(labels[0], 0)
        self.assertEqual(labels[3], labels[0])

    # {
    #   "責務": { "test_empty_input": "空のリストを渡すと空のリストを返すことを確かめる" },
    #   "処理": ["[] を渡して [] になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_input(self):
        self.assertEqual(dbscan([]), [])

    # {
    #   "責務": { "test_single_str_is_type_error": "単独の str を渡すと TypeError になることを確かめる" },
    #   "処理": ["文字列を documents に渡して TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_single_str_is_type_error(self):
        with self.assertRaises(TypeError):
            dbscan("東京都千代田区")

    # {
    #   "責務": { "test_non_str_item_is_type_error": "要素が str でないと TypeError になることを確かめる" },
    #   "処理": ["整数を含む documents で TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_item_is_type_error(self):
        with self.assertRaises(TypeError):
            dbscan(["abc", 1])

    # {
    #   "責務": { "test_eps_range": "eps が範囲外または型違いのとき例外になることを確かめる" },
    #   "処理": ["eps=-0.1 と 1.1 で ValueError、\"0.5\" と True で TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_eps_range(self):
        docs = ["abc", "abd"]
        with self.assertRaises(ValueError):
            dbscan(docs, eps=-0.1)
        with self.assertRaises(ValueError):
            dbscan(docs, eps=1.1)
        with self.assertRaises(TypeError):
            dbscan(docs, eps="0.5")
        with self.assertRaises(TypeError):
            dbscan(docs, eps=True)

    # {
    #   "責務": { "test_eps_bounds_accepted": "eps の 0.0 と 1.0 が有効な値であることを確かめる" },
    #   "処理": ["eps=0.0 と 1.0 で例外が出ないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_eps_bounds_accepted(self):
        docs = ["abc", "abc"]
        self.assertEqual(dbscan(docs, eps=0.0, min_pts=2), [0, 0])
        self.assertEqual(dbscan(docs, eps=1.0, min_pts=2), [0, 0])

    # {
    #   "責務": { "test_min_pts_below_one": "min_pts が 1 未満で ValueError になることを確かめる" },
    #   "処理": ["min_pts=0 で ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_min_pts_below_one(self):
        with self.assertRaises(ValueError):
            dbscan(["abc"], min_pts=0)

    # {
    #   "責務": { "test_n_errors": "n が範囲外または型違いのとき例外になることを確かめる" },
    #   "処理": ["n=0 で ValueError、n=2.0 で TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_n_errors(self):
        with self.assertRaises(ValueError):
            dbscan(["abc"], n=0)
        with self.assertRaises(TypeError):
            dbscan(["abc"], n=2.0)


# {
#   "責務": { "TestJapaneseAliases": "日本語の別名が英語名と同じ関数オブジェクトを指すことを確かめる" },
#   "処理": ["別名の is 比較で、同じ関数であることを確かめる"]
# }
class TestJapaneseAliases(unittest.TestCase):

    # {
    #   "責務": { "test_aliases_are_same_objects": "日本語名が英語名と同一の関数オブジェクトであることを確かめる" },
    #   "処理": ["密度クラスタリングと dbscan、ジャッカード距離と jaccard_distance を is で比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_objects(self):
        self.assertIs(日本語.密度クラスタリング, dbscan)
        self.assertIs(日本語.ジャッカード距離, jaccard_distance)


if __name__ == "__main__":
    unittest.main()
