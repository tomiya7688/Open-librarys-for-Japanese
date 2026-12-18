"""japanese_text の unittest。往復変換・濁点と半角カナ・漢字の非変換を確かめる。"""

import unittest

import japanese_text as jt
import 日本語 as alias


# {
#   "責務": {"RoundTripTests": "全角と半角、ひらがなとカタカナを変換して戻すと元に戻ることを確かめる"},
#   "処理": ["半角と全角の往復を確かめる", "ひらがなとカタカナの往復を確かめる"],
#   "フィールド": {}
# }
class RoundTripTests(unittest.TestCase):
    # 往復変換の検査をまとめるテストクラス

    # {
    #   "責務": {"test_ascii_halfwidth_to_fullwidth_and_back": "半角を全角にしてから半角に戻すと元に戻ることを確かめる"},
    #   "処理": ["代表的な半角文字列を全角にして半角に戻す", "元の文字列と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_ascii_halfwidth_to_fullwidth_and_back(self):
        # 記号を含む半角の文字列を、全角と半角の往復にかける
        for text in ["Hello, World!", "abc XYZ 0123456789", "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"]:
            with self.subTest(text=text):
                self.assertEqual(jt.to_halfwidth_ascii(jt.to_fullwidth_ascii(text)), text)

    # {
    #   "責務": {"test_ascii_fullwidth_to_halfwidth_and_back": "全角を半角にしてから全角に戻すと元に戻ることを確かめる"},
    #   "処理": ["代表的な全角文字列を半角にして全角に戻す", "元の文字列と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_ascii_fullwidth_to_halfwidth_and_back(self):
        # 英数字と記号の全角文字列を、半角と全角の往復にかける
        for text in ["ＡＢＣｘｙｚ０１２３", "！＂＃＄％＆＇（）＊＋，－．／", "～｛｜｝"]:
            with self.subTest(text=text):
                self.assertEqual(jt.to_fullwidth_ascii(jt.to_halfwidth_ascii(text)), text)

    # {
    #   "責務": {"test_hiragana_katakana_round_trip": "ひらがなをカタカナにし、ひらがなに戻すと元に戻ることを確かめる"},
    #   "処理": ["ひらがなをカタカナにする", "ひらがなに戻す", "元の文字列と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hiragana_katakana_round_trip(self):
        # 濁点や小書きのかなを含む文字列で往復を確かめる
        text = "あいうえおがぎぐぱぴぷゃゅょっゔゕゖ"
        self.assertEqual(jt.to_hiragana(jt.to_katakana(text)), text)

    # {
    #   "責務": {"test_katakana_hiragana_round_trip": "カタカナをひらがなにし、カタカナに戻すと元に戻ることを確かめる"},
    #   "処理": ["カタカナをひらがなにする", "カタカナに戻す", "元の文字列と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_katakana_hiragana_round_trip(self):
        # 濁点や小書きのカナを含む文字列で往復を確かめる
        text = "アイウエオガギグパピプャュョッヴヵヶ"
        self.assertEqual(jt.to_katakana(jt.to_hiragana(text)), text)


# {
#   "責務": {"DakutenAndHalfwidthKanaTests": "濁点・半濁点と半角カナを 1 文字として扱うことを確かめる"},
#   "処理": ["濁点つきのかなを変換する", "結合用の濁点を結合する", "半角カナを全角にして変換する", "半角の句読点を残す"],
#   "フィールド": {}
# }
class DakutenAndHalfwidthKanaTests(unittest.TestCase):
    # 濁点と半角カナの検査をまとめるテストクラス

    # {
    #   "責務": {"test_dakuten_is_converted_as_one_character": "濁点つきのかなが 1 文字のまま変換されることを確かめる"},
    #   "処理": ["濁点つきのひらがなをカタカナにする", "濁点つきのカタカナをひらがなにする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_dakuten_is_converted_as_one_character(self):
        # 濁点つきのかなは、どちらの方向に変換しても 1 文字のまま
        self.assertEqual(jt.to_katakana("がぎぐげご"), "ガギグゲゴ")
        self.assertEqual(jt.to_hiragana("ガギグゲゴ"), "がぎぐげご")

    # {
    #   "責務": {"test_decomposed_dakuten_is_composed": "結合用の濁点と半濁点が NFKC で 1 文字に結合されることを確かめる"},
    #   "処理": ["基本の文字と結合用の濁点を変換する", "基本の文字と結合用の半濁点を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_decomposed_dakuten_is_composed(self):
        # 基本の文字と結合用の記号は、NFKC を通して 1 文字にそろえる
        self.assertEqual(jt.to_katakana("か\u3099"), "ガ")
        self.assertEqual(jt.to_katakana("は\u309A"), "パ")

    # {
    #   "責務": {"test_halfwidth_katakana_is_converted": "半角カナが全角にされ、濁点と半濁点が 1 文字になることを確かめる"},
    #   "処理": ["半角カナの濁点つき文字をカタカナにする", "半角カナの半濁点つき文字をカタカナにする", "半角カナをひらがなにする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_halfwidth_katakana_is_converted(self):
        # 半角カナは全角にしてから変換する
        self.assertEqual(jt.to_katakana("ｶﾞｷﾞｸﾞ"), "ガギグ")
        self.assertEqual(jt.to_katakana("ﾊﾟﾋﾟ"), "パピ")
        self.assertEqual(jt.to_hiragana("ｶﾞｷﾞ"), "がぎ")

    # {
    #   "責務": {"test_halfwidth_katakana_and_prolonged_mark": "半角の長音記号が NFKC で全角の長音記号になることを確かめる"},
    #   "処理": ["半角の長音記号を含む半角カナをカタカナにする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_halfwidth_katakana_and_prolonged_mark(self):
        # 半角の長音記号は全角の「ー」になる
        self.assertEqual(jt.to_katakana("ｺｰﾋｰ"), "コーヒー")

    # {
    #   "責務": {"test_halfwidth_kana_punctuation_is_kept": "半角の句読点と中点がカナの区間に入らず変わらないことを確かめる"},
    #   "処理": ["半角の句読点と中点を含む文字列をカタカナにする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_halfwidth_kana_punctuation_is_kept(self):
        # 半角の句読点と中点は、カナの区間に入らないため変わらない
        self.assertEqual(jt.to_katakana("ｱ｡ｲ､ｳ･"), "ア｡イ､ウ･")


# {
#   "責務": {"KanjiAndSymbolsTests": "漢字や長音記号など変換の対象外の文字が変わらないことを確かめる"},
#   "処理": ["漢字がどの変換でも変わらないことを確かめる", "長音記号と中点を残す", "変換できない文字を残す", "非文字列で TypeError になることを確かめる"],
#   "フィールド": {}
# }
class KanjiAndSymbolsTests(unittest.TestCase):
    # 変換の対象外の文字を検査するテストクラス

    # {
    #   "責務": {"test_kanji_is_not_converted": "漢字がどの変換を通しても変わらないことを確かめる"},
    #   "処理": ["漢字を各変換関数に通す", "変換前と変換後を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kanji_is_not_converted(self):
        # 漢字は、どの変換を通しても変わらない
        kanji = "漢字日本語東京"
        self.assertEqual(jt.to_katakana(kanji), kanji)
        self.assertEqual(jt.to_hiragana(kanji), kanji)
        self.assertEqual(jt.to_halfwidth_ascii(kanji), kanji)
        self.assertEqual(jt.to_fullwidth_ascii(kanji), kanji)
        self.assertEqual(jt.normalize_japanese(kanji), kanji)

    # {
    #   "責務": {"test_prolonged_mark_and_middle_dot_are_kept": "長音記号と中点がかなの変換で変わらないことを確かめる"},
    #   "処理": ["長音記号と中点をカタカナにする", "カタカナと中点と長音記号をひらがなにする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_prolonged_mark_and_middle_dot_are_kept(self):
        # 長音記号「ー」と中点「・」は、かなの変換の対象にしない
        self.assertEqual(jt.to_katakana("ー・"), "ー・")
        self.assertEqual(jt.to_hiragana("カ・ー"), "か・ー")

    # {
    #   "責務": {"test_unknown_characters_are_kept": "変換できない文字がそのまま残ることを確かめる"},
    #   "処理": ["変換できない文字を含む文字列を半角にする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_unknown_characters_are_kept(self):
        # 変換できない文字は、そのまま残す
        self.assertEqual(jt.to_halfwidth_ascii("ＡＢ漢字😀"), "AB漢字😀")

    # {
    #   "責務": {"test_non_string_raises_type_error": "str 以外の引数で TypeError が送出されることを確かめる"},
    #   "処理": ["整数を to_katakana に渡す", "TypeError が送出されるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_string_raises_type_error(self):
        # str 以外の値は TypeError にする
        with self.assertRaises(TypeError):
            jt.to_katakana(123)


# {
#   "責務": {"NormalizeTests": "normalize_japanese が英数字を半角にしかなをカタカナに揃えることを確かめる"},
#   "処理": ["英数字とひらがなが混ざった文字列を正規化する", "半角カナが混ざった文字列を正規化する"],
#   "フィールド": {}
# }
class NormalizeTests(unittest.TestCase):
    # 正規化の検査をまとめるテストクラス

    # {
    #   "責務": {"test_normalize_mixed_text": "英数字を半角にし、かなとカナをカタカナに揃えることを確かめる"},
    #   "処理": ["英数字とひらがなが混ざった文字列を正規化する", "半角カナが混ざった文字列を正規化する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_normalize_mixed_text(self):
        # 英数字は半角、ひらがなとカナはカタカナに揃える
        self.assertEqual(jt.normalize_japanese("ひらがなＡＢＣ１２３！"), "ヒラガナABC123!")
        self.assertEqual(jt.normalize_japanese("ｶﾀｶﾅ漢字"), "カタカナ漢字")


# {
#   "責務": {"AliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["別名モジュールの各別名を英語名の関数と比べる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 別名の検査をまとめるテストクラス

    # {
    #   "責務": {"test_aliases_point_to_same_functions": "各別名が英語名と同じ関数オブジェクトを指すことを確かめる"},
    #   "処理": ["5 つの別名を英語名の関数と同一性で比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_point_to_same_functions(self):
        # 別名は関数オブジェクトそのものを指す
        self.assertIs(alias.半角英数に変換, jt.to_halfwidth_ascii)
        self.assertIs(alias.全角英数に変換, jt.to_fullwidth_ascii)
        self.assertIs(alias.カタカナに変換, jt.to_katakana)
        self.assertIs(alias.ひらがなに変換, jt.to_hiragana)
        self.assertIs(alias.日本語を正規化, jt.normalize_japanese)


if __name__ == "__main__":
    unittest.main()
