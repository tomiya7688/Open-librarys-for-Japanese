"""jp_knn の単体テスト（unittest）。

期待値は、設計書の規則（多数決・同数の扱い・検査の条件）から手計算した値だけを書く。
"""

import unittest

from jp_knn import KNNClassifier, predict_one
import 日本語


class TestSeparableGroups(unittest.TestCase):
    """直線で分かれる 2 群の分類のテスト。"""

    def setUp(self):
        # 原点付近の群 a と、(5, 5) 付近の群 b
        self.points = [[0, 0], [0, 1], [1, 0], [5, 5], [5, 6], [6, 5]]
        self.labels = ["a", "a", "a", "b", "b", "b"]

    def test_predict_separates_two_groups(self):
        # 各群の近くの点は、その群のラベルになる
        model = KNNClassifier(k=3).fit(self.points, self.labels)
        self.assertEqual(model.predict([[0.5, 0.5], [5.5, 5.5]]), ["a", "b"])

    def test_predict_one_matches_predict(self):
        # 1 点の予測は、複数点の予測の 1 要素と同じ結果になる
        model = KNNClassifier(k=3).fit(self.points, self.labels)
        self.assertEqual(predict_one(model, [0.5, 0.5]), "a")
        self.assertEqual(predict_one(model, [5.5, 5.5]), "b")

    def test_k_equal_to_one_uses_nearest_point(self):
        # k=1 なら、最も近い 1 点のラベルがそのまま答えになる
        model = KNNClassifier(k=1).fit(self.points, self.labels)
        self.assertEqual(model.predict([[4.9, 5.2]]), ["b"])

    def test_predict_empty_list_returns_empty_list(self):
        # 予測する点が無いときは空の list を返す
        model = KNNClassifier(k=1).fit(self.points, self.labels)
        self.assertEqual(model.predict([]), [])

    def test_default_k_is_three(self):
        # 既定の k は 3 なので、k=3 と同じ結果になる
        model = KNNClassifier().fit(self.points, self.labels)
        self.assertEqual(model.k, 3)
        self.assertEqual(model.predict([[0.5, 0.5]]), ["a"])


class TestTieBreaking(unittest.TestCase):
    """得票が同数のときの扱いのテスト。"""

    def setUp(self):
        # 原点の a と、(2, 0) の b。k=2 だと常に 1 票ずつになる
        self.points = [[0, 0], [2, 0]]
        self.labels = ["a", "b"]

    def test_tie_uses_label_of_nearer_point(self):
        # 同数のとき、最も近い点のラベル（a）を採用する
        model = KNNClassifier(k=2).fit(self.points, self.labels)
        self.assertEqual(model.predict([[0.5, 0]]), ["a"])

    def test_tie_uses_other_label_when_it_is_nearer(self):
        # 近い点が b 側なら、同数でも b を採用する
        model = KNNClassifier(k=2).fit(self.points, self.labels)
        self.assertEqual(model.predict([[1.5, 0]]), ["b"])

    def test_equal_distance_uses_earlier_training_point(self):
        # 距離が同じなら、学習データの先頭に近い（番号が小さい）点のラベルを採用する
        model = KNNClassifier(k=2).fit(self.points, self.labels)
        self.assertEqual(model.predict([[1, 0]]), ["a"])

        # 学習データの順番を入れ替えると、先頭になる点のラベルが変わる
        reversed_model = KNNClassifier(k=2).fit(
            [[2, 0], [0, 0]], ["b", "a"]
        )
        self.assertEqual(reversed_model.predict([[1, 0]]), ["b"])


class TestFitErrors(unittest.TestCase):
    """fit の検査のテスト。"""

    def test_length_mismatch_raises_value_error(self):
        # points と labels の長さが違えば ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=1).fit([[0, 0], [1, 1]], ["a"])

    def test_k_larger_than_training_size_raises_value_error(self):
        # k が学習点数を超えると ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=3).fit([[0, 0], [1, 1]], ["a", "b"])

    def test_empty_training_data_raises_value_error(self):
        # 学習点が 0 個なら、k が 1 以上なので ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=1).fit([], [])

    def test_mixed_dimensions_raise_value_error(self):
        # 点どうしの次元が違えば ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=1).fit([[0, 0], [1]], ["a", "b"])

    def test_nan_point_raises_value_error(self):
        # NaN の成分は ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=1).fit([[float("nan"), 0]], ["a"])

    def test_bool_component_raises_type_error(self):
        # bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            KNNClassifier(k=1).fit([[True, 0]], ["a"])


class TestConstructorErrors(unittest.TestCase):
    """k の検査のテスト。"""

    def test_k_below_one_raises_value_error(self):
        # k が 0 なら ValueError
        with self.assertRaises(ValueError):
            KNNClassifier(k=0)

    def test_k_not_int_raises_type_error(self):
        # k が float や bool なら TypeError
        with self.assertRaises(TypeError):
            KNNClassifier(k=1.0)
        with self.assertRaises(TypeError):
            KNNClassifier(k=True)


class TestNotFitted(unittest.TestCase):
    """fit の前の予測のテスト。"""

    def test_predict_before_fit_raises_runtime_error(self):
        # 未学習の predict は RuntimeError
        with self.assertRaises(RuntimeError):
            KNNClassifier(k=1).predict([[0, 0]])

    def test_predict_one_before_fit_raises_runtime_error(self):
        # 未学習の predict_one も RuntimeError
        with self.assertRaises(RuntimeError):
            predict_one(KNNClassifier(k=1), [0, 0])

    def test_predict_one_rejects_non_classifier(self):
        # KNNClassifier 以外のモデルは TypeError
        with self.assertRaises(TypeError):
            predict_one("model", [0, 0])


class TestDimensionCheck(unittest.TestCase):
    """予測する点の次元の検査のテスト。"""

    def test_predict_dimension_mismatch_raises_value_error(self):
        # 学習データと次元が違う点の予測は ValueError
        model = KNNClassifier(k=1).fit([[0, 0], [1, 1]], ["a", "b"])
        with self.assertRaises(ValueError):
            model.predict([[0, 0, 0]])

    def test_predict_one_dimension_mismatch_raises_value_error(self):
        # 1 点の予測でも次元の違いは ValueError
        model = KNNClassifier(k=1).fit([[0, 0], [1, 1]], ["a", "b"])
        with self.assertRaises(ValueError):
            predict_one(model, [0])


class TestRefit(unittest.TestCase):
    """fit を繰り返したときのテスト。"""

    def test_second_fit_replaces_training_data(self):
        # 2 回目の fit で学習データが置き換わる
        model = KNNClassifier(k=1)
        model.fit([[0, 0]], ["a"])
        model.fit([[0, 0]], ["b"])
        self.assertEqual(model.predict([[0, 0]]), ["b"])

    def test_failed_fit_keeps_previous_state(self):
        # 失敗した fit は以前の学習データを壊さない
        model = KNNClassifier(k=1).fit([[0, 0]], ["a"])
        with self.assertRaises(ValueError):
            model.fit([[0, 0], [1, 1]], ["a"])
        self.assertEqual(model.predict([[0, 0]]), ["a"])


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名のテスト。"""

    def test_class_alias_is_same_object(self):
        # k 近傍分類器は KNNClassifier と同じクラス
        self.assertIs(日本語.k_近傍分類器, KNNClassifier)

    def test_function_alias_is_same_object(self):
        # 1 点の予測は predict_one と同じ関数
        self.assertIs(getattr(日本語, "1_点の予測"), predict_one)

    def test_alias_can_be_used(self):
        # 日本語の名前でも分類できる
        model = 日本語.k_近傍分類器(k=1).fit([[0, 0], [5, 5]], ["a", "b"])
        self.assertEqual(getattr(日本語, "1_点の予測")(model, [4, 4]), "b")


if __name__ == "__main__":
    unittest.main()
