import unittest

from jp_mann_whitney import mann_whitney_u
import 日本語


# {
#   "責務": { "TestMannWhitneyU": "mann_whitney_u の U 統計量・p値・例外・別名を検証する" },
#   "処理": [
#     "手計算の U と正規近似の p 値を照合する",
#     "同順位を含むケースを照合する",
#     "空の入力の例外を確認する",
#     "全要素が同じ場合の p 値 1.0 を確認する",
#     "x と y を入れ替えると U が n1*n2 - U になることを確認する",
#     "日本語の別名と再公開を確認する"
#   ]
# }
class TestMannWhitneyU(unittest.TestCase):
    # {
    #   "責務": { "test_hand_calculated": "分離した2標本で手計算の U と p 値を照合する" },
    #   "処理": ["x=[1,2,3], y=[4,5,6] の U は 0 になることを確認する", "連続補正付きの正規近似 p 値を照合する"]
    # }
    def test_hand_calculated(self):
        # 手計算: R_x = 6, U = 6 - 6 = 0, μ = 4.5, σ² = 9/12 * 7 = 5.25
        u, p = mann_whitney_u([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(p, 0.0808555983700523, places=10)

    # {
    #   "責務": { "test_with_ties": "同順位を含む標本で平均順位と分散補正を照合する" },
    #   "処理": ["x=[1,2,2], y=[2,3] の平均順位による U が 1 になることを確認する", "同順位の分散補正を含む p 値を照合する"]
    # }
    def test_with_ties(self):
        # 手計算: 値2は順位2〜4の平均3。R_x = 1 + 3 + 3 = 7, U = 7 - 6 = 1
        # 分散: Σ(t³-t) = 24, σ² = 6/12 * (6 - 24/20) = 2.4
        u, p = mann_whitney_u([1, 2, 2], [2, 3])
        self.assertAlmostEqual(u, 1.0)
        self.assertAlmostEqual(p, 0.33292160806556603, places=10)

    # {
    #   "責務": { "test_empty_input_raises": "空の標本が ValueError になることを確認する" },
    #   "処理": ["x が空の場合を確認する", "y が空の場合を確認する"]
    # }
    def test_empty_input_raises(self):
        with self.assertRaises(ValueError):
            mann_whitney_u([], [1, 2])
        with self.assertRaises(ValueError):
            mann_whitney_u([1, 2], [])

    # {
    #   "責務": { "test_all_equal_p_is_one": "全要素が同じ場合に p 値が 1.0 になることを確認する" },
    #   "処理": ["全要素が同じ標本で p 値 1.0 を確認する", "U が n1*n2/2 になることを確認する"]
    # }
    def test_all_equal_p_is_one(self):
        u, p = mann_whitney_u([1, 1, 1], [1, 1])
        self.assertEqual(p, 1.0)
        self.assertAlmostEqual(u, 3.0)

    # {
    #   "責務": { "test_symmetry": "x と y を入れ替えると U が n1*n2 - U になることを確認する" },
    #   "処理": ["同順位のない例で入れ替えの U を確認する", "同順位を含む例で入れ替えの U を確認する", "両側 p 値が入れ替えで変わらないことを確認する"]
    # }
    def test_symmetry(self):
        # 分離した例: n1*n2 = 9, U = 0 → 入れ替え後は 9
        u1, p1 = mann_whitney_u([1, 2, 3], [4, 5, 6])
        u2, p2 = mann_whitney_u([4, 5, 6], [1, 2, 3])
        self.assertAlmostEqual(u2, 3 * 3 - u1)
        self.assertAlmostEqual(p1, p2, places=12)

        # 同順位を含む例: n1*n2 = 6, U = 1 → 入れ替え後は 5
        u3, p3 = mann_whitney_u([1, 2, 2], [2, 3])
        u4, p4 = mann_whitney_u([2, 3], [1, 2, 2])
        self.assertAlmostEqual(u4, 3 * 2 - u3)
        self.assertAlmostEqual(p3, p4, places=12)

    # {
    #   "責務": { "test_japanese_alias": "日本語の別名と英語名の再公開が同じ関数を指すことを確認する" },
    #   "処理": ["日本語の別名が mann_whitney_u と同じ関数であることを確認する", "パッケージから英語名を取り出せることを確認する"]
    # }
    def test_japanese_alias(self):
        self.assertIs(日本語.マンホイットニーU検定, mann_whitney_u)
        import jp_mann_whitney
        self.assertIs(jp_mann_whitney.mann_whitney_u, mann_whitney_u)


if __name__ == "__main__":
    unittest.main()
