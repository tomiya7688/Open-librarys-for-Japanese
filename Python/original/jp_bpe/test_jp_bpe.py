"""jp_bpe の単体テストです。

実行: python3 -I -m unittest discover -s Python/original/jp_bpe -p "test_*.py" -v
"""

import unittest

from jp_bpe import BPE
import 日本語


class TestRoundTrip(unittest.TestCase):
    """decode(encode(x)) が元の文字列と一致することを確かめるテストです。"""

    def test_roundtrip_after_fit(self):
        # 学習後も、いろいろな文字列が元に戻ること
        texts = ["日本語の文章です。", "ありがとうございます", "aaaaabbbbb"]
        samples = [
            "",
            "日本語",
            "ありがとう",
            "aaaa",
            "ab ba\n\t",
            "絵文字😀と記号!?",
            "漢字かな交じり文",
        ]
        for merges in (0, 1, 5, 20):
            model = BPE()
            model.fit(texts, merges=merges)
            for sample in samples:
                with self.subTest(merges=merges, sample=sample):
                    self.assertEqual(model.decode(model.encode(sample)), sample)

    def test_roundtrip_untrained(self):
        # 未学習のモデルでも元に戻ること
        model = BPE()
        self.assertEqual(model.decode(model.encode("日本語")), "日本語")


class TestFrequentPair(unittest.TestCase):
    """頻出の隣接ペアが1つのトークンになることを確かめるテストです。"""

    def test_most_frequent_pair_becomes_one_token(self):
        # ab は3回、bc は3回、ca は2回。同頻度の ab と bc は辞書順で先の ab が選ばれる
        model = BPE()
        model.fit(["abcabcabc", "x"], merges=1)
        self.assertEqual(model.encode("abc"), ["ab", "c"])

    def test_repeated_merges_build_longer_token(self):
        # 2回目の結合で ab と c が連結され、abc が1つのトークンになる
        model = BPE()
        model.fit(["abcabcabc", "x"], merges=2)
        self.assertEqual(model.encode("abc"), ["abc"])

    def test_japanese_frequent_pair(self):
        # 日本語の頻出ペア「日本」が1つのトークンになる
        model = BPE()
        model.fit(["日本の日本語"] * 3, merges=1)
        self.assertEqual(model.encode("日本"), ["日本"])


class TestTieBreak(unittest.TestCase):
    """同じ頻度のペアを辞書順で選ぶことを確かめるテストです。"""

    def test_tie_selects_lexicographically_first_pair(self):
        # ab と ba は同じ頻度 1 なので、辞書順で先の ab が選ばれる
        model = BPE()
        model.fit(["ba", "ab"], merges=1)
        self.assertEqual(model.encode("ab"), ["ab"])
        self.assertEqual(model.encode("ba"), ["b", "a"])

    def test_fit_is_reproducible(self):
        # 同じ入力からは同じ規則が得られる
        texts = ["日本語処理", "日本語学習", "語学学習"]
        first = BPE()
        first.fit(texts, merges=5)
        second = BPE()
        second.fit(texts, merges=5)
        sample = "日本語学習処理"
        self.assertEqual(first.encode(sample), second.encode(sample))


class TestFitBehavior(unittest.TestCase):
    """学習の境界条件を確かめるテストです。"""

    def test_untrained_encode_splits_by_character(self):
        # 学習していないモデルは文字単位の分割を返す
        self.assertEqual(BPE().encode("日本語"), ["日", "本", "語"])

    def test_merges_zero_is_character_split(self):
        # merges=0 のときは規則が空で、文字単位になる
        model = BPE()
        model.fit(["日本語日本語"], merges=0)
        self.assertEqual(model.encode("日本語"), ["日", "本", "語"])

    def test_empty_string_encodes_to_empty_list(self):
        # 空文字列は空のリストになり、空文字列に戻る
        model = BPE()
        model.fit(["日本語"], merges=3)
        self.assertEqual(model.encode(""), [])
        self.assertEqual(model.decode([]), "")

    def test_pairs_do_not_cross_text_boundary(self):
        # 文章をまたぐ ab は数えないので、結合されない
        model = BPE()
        model.fit(["a", "b"], merges=1)
        self.assertEqual(model.encode("ab"), ["a", "b"])

    def test_stops_early_when_no_pair_remains(self):
        # 結合できるペアが無くなったら、merges に達していなくても終わる
        model = BPE()
        model.fit(["ab"], merges=5)
        self.assertEqual(model.encode("ab"), ["ab"])

    def test_refit_replaces_previous_rules(self):
        # 再学習すると前の規則は残らない
        model = BPE()
        model.fit(["abab"], merges=1)
        model.fit(["xyz"], merges=0)
        self.assertEqual(model.encode("abab"), ["a", "b", "a", "b"])

    def test_fit_returns_none(self):
        # fit の戻り値は None
        self.assertIsNone(BPE().fit(["日本語"], merges=1))

    def test_accepts_generator(self):
        # ジェネレーターも文章の列として受け付ける
        model = BPE()
        model.fit((t for t in ["abc", "abc"]), merges=1)
        self.assertEqual(model.encode("abc"), ["ab", "c"])


class TestDecode(unittest.TestCase):
    """decode の動作を確かめるテストです。"""

    def test_decode_joins_tokens(self):
        # トークンを連結して文字列にする
        self.assertEqual(BPE().decode(["日本", "語"]), "日本語")

    def test_decode_accepts_iterable(self):
        # 反復可能オブジェクトも受け付ける
        self.assertEqual(BPE().decode(t for t in ["a", "b"]), "ab")


class TestInvalidArguments(unittest.TestCase):
    """不正な引数で例外になることを確かめるテストです。"""

    def test_negative_merges_raises_value_error(self):
        with self.assertRaises(ValueError):
            BPE().fit(["abc"], merges=-1)

    def test_non_int_merges_raises_type_error(self):
        for bad in (1.5, "3", None):
            with self.subTest(merges=bad):
                with self.assertRaises(TypeError):
                    BPE().fit(["abc"], merges=bad)

    def test_bool_merges_raises_type_error(self):
        # bool は int の一種だが、結合回数としては拒否する
        with self.assertRaises(TypeError):
            BPE().fit(["abc"], merges=True)

    def test_single_str_texts_raises_type_error(self):
        # 単独の str は文字ごとの文章とみなされるので拒否する
        with self.assertRaises(TypeError):
            BPE().fit("abc")

    def test_non_str_text_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            BPE().fit(["abc", 1])

    def test_non_str_encode_argument_raises_type_error(self):
        with self.assertRaises(TypeError):
            BPE().encode(123)

    def test_single_str_tokens_raises_type_error(self):
        with self.assertRaises(TypeError):
            BPE().decode("abc")

    def test_non_str_token_raises_type_error(self):
        with self.assertRaises(TypeError):
            BPE().decode(["a", 1])


class TestJapaneseAlias(unittest.TestCase):
    """日本語の別名が英語名と同じ物を指すことを確かめるテストです。"""

    def test_class_alias_is_same_object(self):
        self.assertIs(日本語.バイトペア符号化, BPE)

    def test_method_aliases_work(self):
        # 日本語名のメソッドで学習・符号化・復号ができる
        model = 日本語.バイトペア符号化()
        model.学習(["abcabcabc"], merges=1)
        tokens = model.符号化("abc")
        self.assertEqual(tokens, ["ab", "c"])
        self.assertEqual(model.復号(tokens), "abc")


if __name__ == "__main__":
    unittest.main()
