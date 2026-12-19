"""jp_mora の unittest。拍の規則（拗音・小書き・促音・撥音・長音）と、is_mora_boundary との一致、例外を確かめる。"""

import unittest

import jp_mora as jm
import 日本語 as alias


# {
#   "責務": {"MoraSplitTests": "split_mora が拍の規則どおりに分けることを確かめる"},
#   "処理": ["清音・濁音・半濁音を確かめる", "拗音と小書きを確かめる", "促音・撥音・長音を確かめる", "空文字列・漢字・記号を確かめる"],
#   "フィールド": {}
# }
class MoraSplitTests(unittest.TestCase):
    # 拍への分け方をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_seion_dakuon_handakuon": "清音・濁音・半濁音が 1 文字 1 拍になることを確かめる"},
    #   "処理": ["清音の語を分ける", "濁音と半濁音の語を分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_seion_dakuon_handakuon(self):
        # 1 字ずつが 1 拍になる（ひらがな・カタカナとも）
        self.assertEqual(jm.split_mora("にほん"), ["に", "ほ", "ん"])
        self.assertEqual(jm.split_mora("がぎぐげご"), ["が", "ぎ", "ぐ", "げ", "ご"])
        self.assertEqual(jm.split_mora("ぱぴぷぺぽ"), ["ぱ", "ぴ", "ぷ", "ぺ", "ぽ"])
        self.assertEqual(jm.split_mora("ニホン"), ["ニ", "ホ", "ン"])

    # {
    #   "責務": {"test_kyoon_is_one_mora": "拗音（い段＋ゃゅょ）が 2 文字で 1 拍になることを確かめる"},
    #   "処理": ["きゃく・しゅ・ちょを分ける", "カタカナの拗音を分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kyoon_is_one_mora(self):
        # 拗音は直前の仮名と合わせて 1 拍になる
        self.assertEqual(jm.split_mora("きゃく"), ["きゃ", "く"])
        self.assertEqual(jm.split_mora("しゅ"), ["しゅ"])
        self.assertEqual(jm.split_mora("ちょ"), ["ちょ"])
        self.assertEqual(jm.split_mora("シャツ"), ["シャ", "ツ"])

    # {
    #   "責務": {"test_small_kana_with_vowel": "小書きの母音（ぁぃぅぇぉ）が直前の仮名と 1 拍になることを確かめる"},
    #   "処理": ["ふぁ・てぃを分ける", "ウェ・ヴァ（カタカナ）を分ける", "くゎを分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_small_kana_with_vowel(self):
        # 外来音の組み合わせも 1 拍になる
        self.assertEqual(jm.split_mora("ふぁ"), ["ふぁ"])
        self.assertEqual(jm.split_mora("てぃ"), ["てぃ"])
        self.assertEqual(jm.split_mora("ウェルカム"), ["ウェ", "ル", "カ", "ム"])
        self.assertEqual(jm.split_mora("ヴァイオリン"), ["ヴァ", "イ", "オ", "リ", "ン"])
        self.assertEqual(jm.split_mora("くゎ"), ["くゎ"])

    # {
    #   "責務": {"test_sokuon_is_one_mora": "促音（っ・ッ）が 1 拍になることを確かめる"},
    #   "処理": ["がっこうを分ける", "きって・マッチを分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sokuon_is_one_mora(self):
        # 促音は独立した 1 拍になる
        self.assertEqual(jm.split_mora("がっこう"), ["が", "っ", "こ", "う"])
        self.assertEqual(jm.split_mora("きって"), ["き", "っ", "て"])
        self.assertEqual(jm.split_mora("マッチ"), ["マ", "ッ", "チ"])

    # {
    #   "責務": {"test_sokuon_does_not_join_small_kana": "促音の直後の小書きの仮名は促音と結び付かないことを確かめる"},
    #   "処理": ["「っゃ」の並びを分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sokuon_does_not_join_small_kana(self):
        # 促音は基になる仮名ではないため、直後の小書きは別の拍になる
        self.assertEqual(jm.split_mora("っゃ"), ["っ", "ゃ"])

    # {
    #   "責務": {"test_hatsuon_is_one_mora": "撥音（ん・ン）が 1 拍になることを確かめる"},
    #   "処理": ["ニッポンを分ける", "「ほんや」と「ん」だけを分ける", "撥音の直後の小書きを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hatsuon_is_one_mora(self):
        # 撥音は 1 拍として数える
        self.assertEqual(jm.split_mora("ニッポン"), ["ニ", "ッ", "ポ", "ン"])
        self.assertEqual(jm.split_mora("ほんや"), ["ほ", "ん", "や"])
        self.assertEqual(jm.split_mora("ん"), ["ん"])
        # 撥音は基になる仮名ではないため、直後の小書きとは結び付かない
        self.assertEqual(jm.split_mora("んゃ"), ["ん", "ゃ"])

    # {
    #   "責務": {"test_choonpu_is_separate_mora": "長音（ー）が直前の拍に含まれず独立した 1 拍になることを確かめる"},
    #   "処理": ["コーヒーを分ける", "ラーメンを分ける", "ー だけの文字列を分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_choonpu_is_separate_mora(self):
        # 長音は直前の拍に含めず、1 拍として数える
        self.assertEqual(jm.split_mora("コーヒー"), ["コ", "ー", "ヒ", "ー"])
        self.assertEqual(jm.split_mora("ラーメン"), ["ラ", "ー", "メ", "ン"])
        self.assertEqual(jm.split_mora("ー"), ["ー"])

    # {
    #   "責務": {"test_empty_string": "空文字列が空のリストになることを確かめる"},
    #   "処理": ["空文字列を分ける", "結果が空のリストか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_string(self):
        # 文字が無ければ拍も無い
        self.assertEqual(jm.split_mora(""), [])

    # {
    #   "責務": {"test_kanji_and_symbols": "漢字・英字・記号が 1 文字 1 拍になることを確かめる"},
    #   "処理": ["漢字混じりの語を分ける", "英字と記号を分ける", "仮名と混ざった語を分ける"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kanji_and_symbols(self):
        # 平仮名・片仮名以外は 1 文字を 1 拍にする
        self.assertEqual(jm.split_mora("日本語"), ["日", "本", "語"])
        self.assertEqual(jm.split_mora("abc!"), ["a", "b", "c", "!"])
        self.assertEqual(jm.split_mora("日本語です"), ["日", "本", "語", "で", "す"])
        # 漢字の直後の小書きは仮名ではないため結び付かない
        self.assertEqual(jm.split_mora("日ゃ"), ["日", "ゃ"])


# {
#   "責務": {"MoraCountTests": "mora_count が拍数を返すことを確かめる"},
#   "処理": ["文字数と拍数が違う語を確かめる", "空文字列と漢字を確かめる"],
#   "フィールド": {}
# }
class MoraCountTests(unittest.TestCase):
    # 拍数の数え方をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_mora_count_examples": "代表的な語の拍数が期待どおりになることを確かめる"},
    #   "処理": ["きゃく・がっこう・にほん・ニッポンの拍数を比べる", "コーヒーと日本語の拍数を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_mora_count_examples(self):
        # 文字数ではなく拍数を返す
        self.assertEqual(jm.mora_count("きゃく"), 2)
        self.assertEqual(jm.mora_count("がっこう"), 4)
        self.assertEqual(jm.mora_count("にほん"), 3)
        self.assertEqual(jm.mora_count("ニッポン"), 4)
        self.assertEqual(jm.mora_count("コーヒー"), 4)
        self.assertEqual(jm.mora_count("日本語"), 3)

    # {
    #   "責務": {"test_mora_count_empty": "空文字列の拍数が 0 になることを確かめる"},
    #   "処理": ["空文字列の拍数を求める", "0 と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_mora_count_empty(self):
        # 空文字列は 0 拍
        self.assertEqual(jm.mora_count(""), 0)

    # {
    #   "責務": {"test_mora_count_equals_split_length": "mora_count が split_mora の長さと一致することを確かめる"},
    #   "処理": ["複数の語について拍数と分けた結果の長さを比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_mora_count_equals_split_length(self):
        # 拍数は必ず split_mora の結果の個数と一致する
        for text in ["きゃく", "ふぁ", "ラーメン", "日本語", "っん", ""]:
            self.assertEqual(jm.mora_count(text), len(jm.split_mora(text)))


# {
#   "責務": {"IsMoraBoundaryTests": "is_mora_boundary が拍の先頭を正しく判定することを確かめる"},
#   "処理": ["拍の先頭と途中の位置を確かめる", "split_mora との一致を確かめる", "範囲外と型の例外を確かめる"],
#   "フィールド": {}
# }
class IsMoraBoundaryTests(unittest.TestCase):
    # 拍の切れ目の判定をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_boundary_positions": "拗音と促音の位置で拍の先頭が正しく判定されることを確かめる"},
    #   "処理": ["きゃくの各位置を判定する", "がっこうの各位置を判定する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_boundary_positions(self):
        # きゃく: 0 は先頭、1（ゃ）は拍の途中、2（く）は先頭
        self.assertTrue(jm.is_mora_boundary("きゃく", 0))
        self.assertFalse(jm.is_mora_boundary("きゃく", 1))
        self.assertTrue(jm.is_mora_boundary("きゃく", 2))
        # がっこう: 先頭は 0・1・2・3 の各位置すべて
        expected = [True, True, True, True]
        actual = [jm.is_mora_boundary("がっこう", i) for i in range(4)]
        self.assertEqual(actual, expected)

    # {
    #   "責務": {"test_boundary_matches_split_mora": "全位置の判定が split_mora の拍の先頭と一致することを確かめる"},
    #   "処理": ["複数の語で、各位置の判定と拍の開始位置を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_boundary_matches_split_mora(self):
        # 拍の開始位置の集合を split_mora から作り、全位置で判定と一致するか確かめる
        for text in ["きゃく", "がっこう", "にほん", "ニッポン", "コーヒー", "ふぁてぃ", "日本語です", "ん゛っゃ"]:
            starts = set()
            position = 0
            for mora in jm.split_mora(text):
                starts.add(position)
                position += len(mora)
            for i in range(len(text)):
                with self.subTest(text=text, index=i):
                    self.assertEqual(jm.is_mora_boundary(text, i), i in starts)

    # {
    #   "責務": {"test_boundary_zero_is_true": "文字列が空でなければ 0 の位置が常に True になることを確かめる"},
    #   "処理": ["非空の文字列で 0 を判定する", "拗音や漢字の先頭でも True になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_boundary_zero_is_true(self):
        # 先頭は必ず拍の先頭になる
        self.assertTrue(jm.is_mora_boundary("ゃ", 0))
        self.assertTrue(jm.is_mora_boundary("日", 0))
        self.assertTrue(jm.is_mora_boundary("きゃ", 0))

    # {
    #   "責務": {"test_index_out_of_range": "範囲外の位置で IndexError になることを確かめる"},
    #   "処理": ["空文字列の 0 を判定する", "長さと同じ位置・負の位置を判定する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_index_out_of_range(self):
        # 空文字列には 0 の位置も無い
        with self.assertRaises(IndexError):
            jm.is_mora_boundary("", 0)
        # 長さと同じ位置は範囲外
        with self.assertRaises(IndexError):
            jm.is_mora_boundary("きゃく", 3)
        with self.assertRaises(IndexError):
            jm.is_mora_boundary("きゃく", 10)
        # 負の位置は範囲外
        with self.assertRaises(IndexError):
            jm.is_mora_boundary("きゃく", -1)

    # {
    #   "責務": {"test_type_errors": "型の誤りで TypeError になることを確かめる"},
    #   "処理": ["text が str でない場合を確かめる", "index が int でない場合を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_errors(self):
        # 文字列以外は拍に分けられない
        with self.assertRaises(TypeError):
            jm.is_mora_boundary(None, 0)
        # 位置は整数で指定する（bool も受け付けない）
        with self.assertRaises(TypeError):
            jm.is_mora_boundary("きゃく", 1.0)
        with self.assertRaises(TypeError):
            jm.is_mora_boundary("きゃく", True)


# {
#   "責務": {"ErrorAndAliasTests": "str 以外の入力の例外と、日本語の別名が同じ関数であることを確かめる"},
#   "処理": ["split_mora と mora_count に str 以外を渡す", "日本語の別名が英語名と同じ関数か確かめる"],
#   "フィールド": {}
# }
class ErrorAndAliasTests(unittest.TestCase):
    # 入力の型と別名の対応をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_non_str_raises_type_error": "split_mora と mora_count が str 以外で TypeError になることを確かめる"},
    #   "処理": ["None・数値・リストを渡す", "TypeError が送出されるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_raises_type_error(self):
        # 型の誤りは早い段階で知らせる
        for bad in [None, 1, ["き", "ゃ"]]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    jm.split_mora(bad)
                with self.assertRaises(TypeError):
                    jm.mora_count(bad)

    # {
    #   "責務": {"test_japanese_aliases_are_same_functions": "日本語の別名が英語名と同じ関数であることを確かめる"},
    #   "処理": ["別名が英語名と同じ関数か確かめる", "別名で拍に分けた結果を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_japanese_aliases_are_same_functions(self):
        # 別名は関数の本体を共有しているため、結果も同じになる
        self.assertIs(alias.拍に分ける, jm.split_mora)
        self.assertIs(alias.拍数, jm.mora_count)
        self.assertIs(alias.拍の切れ目, jm.is_mora_boundary)
        self.assertEqual(alias.拍に分ける("きゃく"), ["きゃ", "く"])
        self.assertEqual(alias.拍数("ニッポン"), 4)
        self.assertTrue(alias.拍の切れ目("きゃく", 2))


if __name__ == "__main__":
    unittest.main()
