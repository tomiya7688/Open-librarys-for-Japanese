# jp_jaro_winkler の単体テストです。
# 既知の例の値、同一・完全不一致、引数の例外、日本語の別名を確認します。

import unittest

from jp_jaro_winkler import jaro, jaro_winkler
import 日本語


# JSON
# {
#   "責務": { "JaroWinklerTest": "jaro と jaro_winkler の値と例外を検証する" },
#   "処理": ["既知の例の値を比べる", "同一・完全不一致・空文字の規則を確認する", "引数の例外を確認する", "日本語の別名を確認する"]
# }
class JaroWinklerTest(unittest.TestCase):

    # JSON
    # {
    #   "責務": { "test_known_example_martha": "MARTHA と MARHTA の既知の値を確認する" },
    #   "処理": ["jaro の値が約 0.9444 であることを確認する", "jaro_winkler の値が約 0.9611 であることを確認する"]
    # }
    def test_known_example_martha(self):
        self.assertAlmostEqual(jaro("MARTHA", "MARHTA"), 0.9444, places=4)
        self.assertAlmostEqual(jaro_winkler("MARTHA", "MARHTA"), 0.9611, places=4)

    # JSON
    # {
    #   "責務": { "test_known_example_dwayne": "DWAYNE と DUANE の既知の値を確認する" },
    #   "処理": ["jaro の値が約 0.8222 であることを確認する", "jaro_winkler の値が 0.84 であることを確認する"]
    # }
    def test_known_example_dwayne(self):
        self.assertAlmostEqual(jaro("DWAYNE", "DUANE"), 0.8222, places=4)
        self.assertAlmostEqual(jaro_winkler("DWAYNE", "DUANE"), 0.84, places=4)

    # JSON
    # {
    #   "責務": { "test_known_example_dixon": "DIXON と DICKSONX の既知の値を確認する" },
    #   "処理": ["jaro の値が約 0.7667 であることを確認する", "jaro_winkler の値が約 0.8133 であることを確認する"]
    # }
    def test_known_example_dixon(self):
        self.assertAlmostEqual(jaro("DIXON", "DICKSONX"), 0.7667, places=4)
        self.assertAlmostEqual(jaro_winkler("DIXON", "DICKSONX"), 0.8133, places=4)

    # JSON
    # {
    #   "責務": { "test_japanese_example": "日本語の短い例の値を確認する" },
    #   "処理": ["「田中」と「田仲」の jaro が約 0.6667 であることを確認する", "jaro_winkler が 0.7 であることを確認する"]
    # }
    def test_japanese_example(self):
        self.assertAlmostEqual(jaro("田中", "田仲"), 2 / 3, places=4)
        self.assertAlmostEqual(jaro_winkler("田中", "田仲"), 0.7, places=4)

    # JSON
    # {
    #   "責務": { "test_identical_is_one": "同一文字列は両関数とも 1.0 になることを確認する" },
    #   "処理": ["英字と日本語の同一文字列で 1.0 を確認する"]
    # }
    def test_identical_is_one(self):
        self.assertEqual(jaro("MARTHA", "MARTHA"), 1.0)
        self.assertEqual(jaro_winkler("MARTHA", "MARTHA"), 1.0)
        self.assertEqual(jaro("山田太郎", "山田太郎"), 1.0)
        self.assertEqual(jaro_winkler("山田太郎", "山田太郎"), 1.0)

    # JSON
    # {
    #   "責務": { "test_completely_different_is_zero": "完全に違う文字列は 0.0 になることを確認する" },
    #   "処理": ["英字と日本語の完全に違う組で 0.0 を確認する"]
    # }
    def test_completely_different_is_zero(self):
        self.assertEqual(jaro("abc", "xyz"), 0.0)
        self.assertEqual(jaro_winkler("abc", "xyz"), 0.0)
        self.assertEqual(jaro("あいう", "かきく"), 0.0)
        self.assertEqual(jaro_winkler("あいう", "かきく"), 0.0)

    # JSON
    # {
    #   "責務": { "test_empty_strings": "空文字の規則（両方空は 1.0、片方だけ空は 0.0）を確認する" },
    #   "処理": ["両方空で 1.0 を確認する", "片方だけ空で 0.0 を両向きで確認する"]
    # }
    def test_empty_strings(self):
        self.assertEqual(jaro("", ""), 1.0)
        self.assertEqual(jaro_winkler("", ""), 1.0)
        self.assertEqual(jaro("", "a"), 0.0)
        self.assertEqual(jaro("a", ""), 0.0)
        self.assertEqual(jaro_winkler("", "a"), 0.0)
        self.assertEqual(jaro_winkler("a", ""), 0.0)

    # JSON
    # {
    #   "責務": { "test_prefix_scale_zero_equals_jaro": "prefix_scale が 0.0 なら jaro と同じ値になることを確認する" },
    #   "処理": ["MARTHA と MARHTA で prefix_scale=0.0 の結果が jaro と一致することを確認する"]
    # }
    def test_prefix_scale_zero_equals_jaro(self):
        self.assertAlmostEqual(
            jaro_winkler("MARTHA", "MARHTA", prefix_scale=0.0),
            jaro("MARTHA", "MARHTA"),
        )

    # JSON
    # {
    #   "責務": { "test_prefix_capped_at_four": "接頭辞の加点は最大 4 文字までであることを確認する" },
    #   "処理": ["5 文字共通の接頭辞で、加点が 4 文字分と同じになることを確認する"]
    # }
    def test_prefix_capped_at_four(self):
        score = jaro("ABCDEF", "ABCDEG")
        expected = score + 4 * 0.1 * (1.0 - score)
        self.assertAlmostEqual(jaro_winkler("ABCDEF", "ABCDEG"), expected, places=9)

    # JSON
    # {
    #   "責務": { "test_prefix_scale_range": "prefix_scale の範囲の境界と範囲外を確認する" },
    #   "処理": ["0.0 と 0.25 は受け入れる", "負の値、0.25 を超える値、NaN は ValueError にする"]
    # }
    def test_prefix_scale_range(self):
        jaro_winkler("MARTHA", "MARHTA", prefix_scale=0.0)
        jaro_winkler("MARTHA", "MARHTA", prefix_scale=0.25)
        with self.assertRaises(ValueError):
            jaro_winkler("MARTHA", "MARHTA", prefix_scale=-0.1)
        with self.assertRaises(ValueError):
            jaro_winkler("MARTHA", "MARHTA", prefix_scale=0.3)
        with self.assertRaises(ValueError):
            jaro_winkler("MARTHA", "MARHTA", prefix_scale=float("nan"))

    # JSON
    # {
    #   "責務": { "test_type_errors": "型違いが TypeError になることを確認する" },
    #   "処理": ["文字列でない引数を両関数に渡し TypeError を確認する", "数値でない prefix_scale と bool を TypeError で確認する"]
    # }
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            jaro(1, "a")
        with self.assertRaises(TypeError):
            jaro("a", None)
        with self.assertRaises(TypeError):
            jaro_winkler(b"a", "a")
        with self.assertRaises(TypeError):
            jaro_winkler("a", "a", prefix_scale="0.1")
        with self.assertRaises(TypeError):
            jaro_winkler("a", "a", prefix_scale=True)

    # JSON
    # {
    #   "責務": { "test_japanese_aliases": "日本語の別名が英語名と同じ関数を指すことを確認する" },
    #   "処理": ["ジャロが jaro と同一オブジェクトであることを確認する", "ジャロ_ウィンクラーが jaro_winkler と同一オブジェクトであることを確認する"]
    # }
    def test_japanese_aliases(self):
        self.assertIs(日本語.ジャロ, jaro)
        self.assertIs(日本語.ジャロ_ウィンクラー, jaro_winkler)


if __name__ == "__main__":
    unittest.main()
