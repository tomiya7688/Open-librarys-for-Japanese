"""yomi_sort_key の unittest。濁音・半濁音・小書き・長音・英字・カタカナとひらがなの同値を確かめる。"""

import unittest

import yomi_sort_key as ysk
import 日本語 as alias


# {
#   "責務": {"DakuonHandakuonTests": "濁音・半濁音を清音に直す規則を確かめる"},
#   "処理": ["ひらがなの濁音・半濁音を変換する", "カタカナの濁音・半濁音を変換する", "ヂ・ヅ・ヴなどの特殊な字を変換する"],
#   "フィールド": {}
# }
class DakuonHandakuonTests(unittest.TestCase):
    # 濁点・半濁点を基本の清音に直す規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_hiragana_dakuon": "ひらがなの濁音が清音に直ることを確かめる"},
    #   "処理": ["が行・ざ行・だ行・ば行の代表的な字を変換する", "期待する清音と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hiragana_dakuon(self):
        # 濁音の清音の対応を確かめる（ぢ・づ も同じ清音に直る）
        self.assertEqual(ysk.sort_key("がぎぐげご"), "かきくけこ")
        self.assertEqual(ysk.sort_key("ざじずぜぞ"), "さしすせそ")
        self.assertEqual(ysk.sort_key("だぢづでど"), "たちつてと")
        self.assertEqual(ysk.sort_key("ばびぶべぼ"), "はひふへほ")

    # {
    #   "責務": {"test_hiragana_handakuon": "ひらがなの半濁音が清音に直ることを確かめる"},
    #   "処理": ["ぱ行の字を変換する", "期待する清音と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hiragana_handakuon(self):
        # 半濁音はは行の清音に直る
        self.assertEqual(ysk.sort_key("ぱぴぷぺぽ"), "はひふへほ")

    # {
    #   "責務": {"test_katakana_dakuon": "カタカナの濁音・半濁音が清音に直ることを確かめる"},
    #   "処理": ["カタカナの濁音・半濁音を変換する", "ヂ・ヅ の特殊な字も確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_katakana_dakuon(self):
        # カタカナの濁音・半濁音を清音に直す（ヂ→ち、ヅ→つ も含む）
        self.assertEqual(ysk.sort_key("ガギグゲゴ"), "かきくけこ")
        self.assertEqual(ysk.sort_key("パピプペポ"), "はひふへほ")
        self.assertEqual(ysk.sort_key("ヂ"), "ち")
        self.assertEqual(ysk.sort_key("ヅ"), "つ")

    # {
    #   "責務": {"test_vu": "ヴが う に直ることを確かめる"},
    #   "処理": ["ヴを変換する", "ヴァ・ヴィの組み合わせも確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_vu(self):
        # ヴは う の基本に直る
        self.assertEqual(ysk.sort_key("ヴ"), "う")
        self.assertEqual(ysk.sort_key("ヴァ"), "うあ")

    # {
    #   "責務": {"test_extra_katakana": "ヷ〜ヺ と ヽ・ヾ が基本の文字に直ることを確かめる"},
    #   "処理": ["ヷ・ヸ・ヹ・ヺ を変換する", "ヽ・ヾ の繰り返しを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_extra_katakana(self):
        # ヷ〜ヺ は わ・い・え・を に直る
        self.assertEqual(ysk.sort_key("ヷヸヹヺ"), "わいえを")
        # ヽ・ヾ は直前の基本の仮名を繰り返す（ヾは濁点を除いた仮名になる）
        self.assertEqual(ysk.sort_key("カヽ"), "かか")
        self.assertEqual(ysk.sort_key("ハヾ"), "はは")
        # 直前が無い時は繰り返さず、ゝ のまま残す
        self.assertEqual(ysk.sort_key("ヽ"), "ゝ")


# {
#   "責務": {"SmallKanaTests": "小書きの文字を通常の文字に直す規則を確かめる"},
#   "処理": ["小書きの母音・拗音・促音を変換する", "ゎ・ヵ・ヶ を変換する"],
#   "フィールド": {}
# }
class SmallKanaTests(unittest.TestCase):
    # 小書きの文字を通常の文字に直す規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_small_vowels": "小書きの母音が通常の母音に直ることを確かめる"},
    #   "処理": ["ぁぃぅぇぉを変換する", "カタカナの小書きも変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_small_vowels(self):
        # 小書きの母音は通常の母音に直る
        self.assertEqual(ysk.sort_key("ぁぃぅぇぉ"), "あいうえお")
        self.assertEqual(ysk.sort_key("ァィゥェォ"), "あいうえお")

    # {
    #   "責務": {"test_small_ya_yu_yo_tsu": "小書きの や・ゆ・よ・つ が通常の文字に直ることを確かめる"},
    #   "処理": ["ゃゅょ を変換する", "っ を変換する", "拗音の例（きゃ）も確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_small_ya_yu_yo_tsu(self):
        # 拗音の小書きは や・ゆ・よ に直り、促音の っ は つ に直る
        self.assertEqual(ysk.sort_key("ゃゅょ"), "やゆよ")
        self.assertEqual(ysk.sort_key("っ"), "つ")
        self.assertEqual(ysk.sort_key("きゃ"), "きや")
        self.assertEqual(ysk.sort_key("がっこう"), "かつこう")

    # {
    #   "責務": {"test_small_wa_ka_ke": "小書きの ゎ・ヵ・ヶ が通常の文字に直ることを確かめる"},
    #   "処理": ["ゎ を変換する", "ヵ・ヶ を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_small_wa_ka_ke(self):
        # ゎ は わ、ヵ は か、ヶ は け に直る
        self.assertEqual(ysk.sort_key("ゎ"), "わ")
        self.assertEqual(ysk.sort_key("ヵヶ"), "かけ")


# {
#   "責務": {"KatakanaHiraganaTests": "カタカナとひらがなが同じキーになることを確かめる"},
#   "処理": ["同じ読みの語を両方の表記で比べる", "混在した表記も比べる"],
#   "フィールド": {}
# }
class KatakanaHiraganaTests(unittest.TestCase):
    # 表記ゆれを同じキーにする規則を確かめるテストクラス

    # {
    #   "責務": {"test_same_key": "カタカナとひらがなの同じ読みが同じキーになることを確かめる"},
    #   "処理": ["カタカナの語とひらがなの語の並べ替えキーを比べる", "混在の語も比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_key(self):
        # 同じ読みならカタカナでもひらがなでも同じキーになる
        self.assertEqual(ysk.sort_key("ガッコウ"), ysk.sort_key("がっこう"))
        self.assertEqual(ysk.sort_key("ラーメン"), ysk.sort_key("らーめん"))
        self.assertEqual(ysk.sort_key("ラーメン"), ysk.sort_key("らあめん"))
        self.assertEqual(ysk.sort_key("カタカナ"), ysk.sort_key("かたかな"))
        self.assertEqual(ysk.sort_key("カタカナ"), ysk.sort_key("カタかな"))


# {
#   "責務": {"ChouonTests": "長音「ー」が直前の仮名の母音に直ることを確かめる"},
#   "処理": ["直前がある長音を変換する", "直前が無い長音を確かめる", "母音を持たない直前の文字を確かめる"],
#   "フィールド": {}
# }
class ChouonTests(unittest.TestCase):
    # 長音の変換規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_long_vowel_after_kana": "長音が直前の仮名の母音に直ることを確かめる"},
    #   "処理": ["カー を変換する（か→あ段）", "いーを変換する（い→い段）", "連続する長音を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_long_vowel_after_kana(self):
        # カー は かあ になる（直前の か の母音は あ）
        self.assertEqual(ysk.sort_key("カー"), "かあ")
        self.assertEqual(ysk.sort_key("キー"), "きい")
        self.assertEqual(ysk.sort_key("スー"), "すう")
        self.assertEqual(ysk.sort_key("ケー"), "けえ")
        self.assertEqual(ysk.sort_key("コー"), "こお")
        # 連続する長音は、直前に変換した母音を使う
        self.assertEqual(ysk.sort_key("カーー"), "かああ")

    # {
    #   "責務": {"test_long_vowel_without_previous": "直前が無い長音がそのまま残ることを確かめる"},
    #   "処理": ["先頭の長音を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_long_vowel_without_previous(self):
        # 直前が無い時は「ー」のまま残す
        self.assertEqual(ysk.sort_key("ー"), "ー")
        self.assertEqual(ysk.sort_key("ーカ"), "ーか")

    # {
    #   "責務": {"test_long_vowel_after_non_vowel": "母音を持たない文字の後の長音が残ることを確かめる"},
    #   "処理": ["ん・漢字・英数字・記号の後の長音を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_long_vowel_after_non_vowel(self):
        # 母音を持たない文字の後は「ー」のまま残す
        self.assertEqual(ysk.sort_key("ンー"), "んー")
        self.assertEqual(ysk.sort_key("東京ー"), "東京ー")
        self.assertEqual(ysk.sort_key("A1ー"), "a1ー")
        self.assertEqual(ysk.sort_key("!ー"), "!ー")


# {
#   "責務": {"EnglishCaseTests": "英字の大小が同じキーになることを確かめる"},
#   "処理": ["大文字の英字を小文字にそろえる", "大小混在の語を比べる"],
#   "フィールド": {}
# }
class EnglishCaseTests(unittest.TestCase):
    # 英字は小文字に揃える規則を確かめるテストクラス

    # {
    #   "責務": {"test_case_insensitive": "英字の大小が同じキーになることを確かめる"},
    #   "処理": ["大文字・小文字・混在の英字を比べる", "英字と仮名が混ざる語も比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_case_insensitive(self):
        # 英字は小文字に揃うので、大小の違いは同じキーになる
        self.assertEqual(ysk.sort_key("ABC"), "abc")
        self.assertEqual(ysk.sort_key("ABC"), ysk.sort_key("abc"))
        self.assertEqual(ysk.sort_key("TokyO"), ysk.sort_key("tokyo"))
        self.assertEqual(ysk.sort_key("ABCカー"), ysk.sort_key("abcかあ"))


# {
#   "責務": {"PassThroughTests": "漢字・記号・英数字が変換されずに残ることを確かめる"},
#   "処理": ["漢字を残すことを確かめる", "記号・数字を残すことを確かめる", "空文字列を確かめる"],
#   "フィールド": {}
# }
class PassThroughTests(unittest.TestCase):
    # 変換の対象外の文字がそのまま残ることを確かめるテストクラス

    # {
    #   "責務": {"test_kanji_and_symbols": "漢字・記号・数字が変わらないことを確かめる"},
    #   "処理": ["漢字の語を変換する", "記号・数字を含む語を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kanji_and_symbols(self):
        # 漢字は読みに変えず、そのまま残す
        self.assertEqual(ysk.sort_key("東京"), "東京")
        self.assertEqual(ysk.sort_key("東京タワー"), "東京たわあ")
        # 記号・数字は変わらない
        self.assertEqual(ysk.sort_key("第1話！"), "第1話！")

    # {
    #   "責務": {"test_empty": "空文字列が空文字列になることを確かめる"},
    #   "処理": ["空文字列を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty(self):
        # 空文字列は空文字列を返す
        self.assertEqual(ysk.sort_key(""), "")
        self.assertEqual(ysk.to_hiragana_base(""), "")


# {
#   "責務": {"TypeErrorTests": "文字列以外を渡したときに TypeError になることを確かめる"},
#   "処理": ["None・数値・バイト列を渡して TypeError を確かめる"],
#   "フィールド": {}
# }
class TypeErrorTests(unittest.TestCase):
    # 入力の型の検査を確かめるテストクラス

    # {
    #   "責務": {"test_non_str_raises": "文字列以外で TypeError が送出されることを確かめる"},
    #   "処理": ["sort_key と to_hiragana_base に文字列以外を渡す", "TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_raises(self):
        # 文字列以外は TypeError にする
        for bad in (None, 1, b"abc", ["か"]):
            with self.assertRaises(TypeError):
                ysk.sort_key(bad)
            with self.assertRaises(TypeError):
                ysk.to_hiragana_base(bad)


# {
#   "責務": {"AliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["並べ替えキーと sort_key が同じ関数か確かめる", "基本のひらがなと to_hiragana_base が同じ関数か確かめる", "別名の結果を確かめる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 日本語の別名モジュールの規則を確かめるテストクラス

    # {
    #   "責務": {"test_alias_is_same_function": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
    #   "処理": ["別名の関数オブジェクトを比べる", "別名で変換した結果を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_is_same_function(self):
        # 別名は同じ関数オブジェクトを指す
        self.assertIs(alias.並べ替えキー, ysk.sort_key)
        self.assertIs(alias.基本のひらがな, ysk.to_hiragana_base)
        # 別名で変換しても結果は同じ
        self.assertEqual(alias.並べ替えキー("ガッコウ"), "かつこう")
        self.assertEqual(alias.基本のひらがな("カー"), "かあ")


# {
#   "責務": {"SortOrderTests": "並べ替えキーで読みの順に並ぶことを確かめる"},
#   "処理": ["表記の違う語を並べ替えキーで並べる", "期待する順になることを確かめる"],
#   "フィールド": {}
# }
class SortOrderTests(unittest.TestCase):
    # 並べ替えの実例で、キーが読みの順を表すことを確かめるテストクラス

    # {
    #   "責務": {"test_sorted_by_reading": "カタカナ・ひらがな・濁音が混ざった語が読みの順に並ぶことを確かめる"},
    #   "処理": ["混在した語をキーで並べる", "期待する順と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sorted_by_reading(self):
        # 濁音・カタカナが混ざっても、読みの順で並ぶ
        words = ["パン", "かさ", "ガッコウ", "さくら"]
        self.assertEqual(sorted(words, key=ysk.sort_key), ["かさ", "ガッコウ", "さくら", "パン"])


if __name__ == "__main__":
    unittest.main()
