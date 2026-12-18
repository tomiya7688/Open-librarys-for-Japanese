"""kana_romaji の unittest。清音・濁音・拗音・促音・撥音・長音の規則と、漢字・英字の非変換を確かめる。"""

import unittest

import kana_romaji as kr
import 日本語 as alias


# {
#   "責務": {"SeionDakuonTests": "清音・濁音・半濁音の変換規則を確かめる"},
#   "処理": ["清音を変換する", "濁音と半濁音を変換する"],
#   "フィールド": {}
# }
class SeionDakuonTests(unittest.TestCase):
    # 1 字ずつの音の対応をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_seion": "清音の代表語が期待どおりに変換されることを確かめる"},
    #   "処理": ["あ行から、わ行とんまでの代表的な語を変換する", "期待するローマ字と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_seion(self):
        # 五十音の清音を行ごとに確かめる（わを・ん は別の規則として扱う）
        cases = {
            "あいうえお": "aiueo",
            "かきくけこ": "kakikukeko",
            "さしすせそ": "sashisuseso",
            "たちつてと": "tachitsuteto",
            "なにぬねの": "naninuneno",
            "はひふへほ": "hahifuheho",
            "まみむめも": "mamimumemo",
            "やゆよ": "yayuyo",
            "らりるれろ": "rarirurero",
            "わ": "wa",
            "を": "o",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)

    # {
    #   "責務": {"test_dakuon": "濁音の代表語が期待どおりに変換されることを確かめる"},
    #   "処理": ["が行からば行までを変換する", "期待するローマ字と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_dakuon(self):
        # 濁音（ぢ・づ は じ・ず と同じ音になる）を確かめる
        cases = {
            "がぎぐげご": "gagigugego",
            "ざじずぜぞ": "zajizuzezo",
            "だぢづでど": "dajizudedo",
            "ばびぶべぼ": "babibubebo",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)

    # {
    #   "責務": {"test_handakuon": "半濁音の代表語が期待どおりに変換されることを確かめる"},
    #   "処理": ["ぱ行を変換する", "期待するローマ字と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_handakuon(self):
        # 半濁音の 5 字を確かめる
        self.assertEqual(kr.to_romaji("ぱぴぷぺぽ"), "papipupepo")


# {
#   "責務": {"YouonSokuonTests": "拗音と促音の変換規則を確かめる"},
#   "処理": ["拗音を行ごとに変換する", "促音が次の子音を重ねることを確かめる"],
#   "フィールド": {}
# }
class YouonSokuonTests(unittest.TestCase):
    # 拗音と促音の規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_youon": "拗音（い段の字に ゃ・ゅ・ょ を続けた音）が期待どおりに変換されることを確かめる"},
    #   "処理": ["き・し・ち・に・ひ・み・り・ぎ・じ・び・ぴの拗音を変換する", "期待するローマ字と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_youon(self):
        # 拗音の代表的な組み合わせを確かめる（じゃ・ぢゃ は同じ ja になる）
        cases = {
            "きゃきゅきょ": "kyakyukyo",
            "しゃしゅしょ": "shashusho",
            "ちゃちゅちょ": "chachucho",
            "にゃにゅにょ": "nyanyunyo",
            "ひゃひゅひょ": "hyahyuhyo",
            "みゃみゅみょ": "myamyumyo",
            "りゃりゅりょ": "ryaryuryo",
            "ぎゃぎゅぎょ": "gyagyugyo",
            "じゃじゅじょ": "jajujo",
            "ぢゃ": "ja",
            "びゃぴゃ": "byapya",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)

    # {
    #   "責務": {"test_sokuon": "促音（っ）が次の音の子音を重ねることを確かめる"},
    #   "処理": ["次が子音で始まる語を変換する", "ch の時は tch になることを確かめる", "末尾や漢字の前の促音は出力しないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sokuon(self):
        # 促音の代表語と、次の音が無い場合を確かめる
        cases = {
            "きって": "kitte",
            "がっこう": "gakkou",
            "まっちゃ": "matcha",
            "ちょっと": "chotto",
            "はっぱ": "happa",
            "ちっぷ": "chippu",
            "あっ": "a",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)

    # {
    #   "責務": {"test_sokuon_before_kanji_or_vowel": "促音の後が漢字や母音の時、子音を重ねないことを確かめる"},
    #   "処理": ["っの後に漢字が続く場合を変換する", "っの後に母音で始まる音が続く場合を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sokuon_before_kanji_or_vowel(self):
        # 促音の後の子音を重ねるのは、かなの子音の音だけ
        self.assertEqual(kr.to_romaji("っ漢字"), "漢字")
        self.assertEqual(kr.to_romaji("っあ"), "a")


# {
#   "責務": {"HatsuonChoonTests": "撥音（ん）と長音（ー）の変換規則を確かめる"},
#   "処理": ["撥音の n と n' を確かめる", "長音が直前の母音字を繰り返すことを確かめる"],
#   "フィールド": {}
# }
class HatsuonChoonTests(unittest.TestCase):
    # 撥音と長音の規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_hatsuon": "撥音（ん）が n になり、次が母音か y の時は n' になることを確かめる"},
    #   "処理": ["次が子音の時は n になることを確かめる", "次が母音や y の時は n' になることを確かめる", "語末の ん は n になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hatsuon(self):
        # 撥音の 3 つの形を確かめる
        cases = {
            "かんい": "kan'i",
            "ほんや": "hon'ya",
            "しんぶん": "shinbun",
            "ぎんこう": "ginkou",
            "ほん": "hon",
            "さんな": "sanna",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)

    # {
    #   "責務": {"test_choon": "長音（ー）が直前の母音字を繰り返すことを確かめる"},
    #   "処理": ["ラーメンなどの語を変換する", "直前が母音字で終わらない時は ー のまま残すことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_choon(self):
        # 長音の代表語と、母音が無い時の扱いを確かめる
        cases = {
            "らーめん": "raamen",
            "おねえさーん": "oneesaan",
            "こーひー": "koohii",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kr.to_romaji(text), expected)
        # 直前が漢字のときは母音が無いため、ー は残す
        self.assertEqual(kr.to_romaji("漢ー"), "漢ー")


# {
#   "責務": {"ParticleTests": "助詞の「は」「を」が判定せず変換されることを確かめる"},
#   "処理": ["は を含む文を変換する", "を単独で変換する"],
#   "フィールド": {}
# }
class ParticleTests(unittest.TestCase):
    # 助詞を判定しない規則を確かめるテストクラス

    # {
    #   "責務": {"test_ha_and_wo_are_not_judged_as_particles": "「は」は ha、「を」は o になり、助詞として判定しないことを確かめる"},
    #   "処理": ["「は」を含む文を変換する", "「を」を含む文を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_ha_and_wo_are_not_judged_as_particles(self):
        # 助詞らしい位置でも規則どおりに変換する（漢字の「本」は残す）
        self.assertEqual(kr.to_romaji("これは本です"), "koreha本desu")
        self.assertEqual(kr.to_romaji("ほんをよむ"), "hon'oyomu")


# {
#   "責務": {"KanaCaseTests": "ひらがなとカタカナ、半角カナの変換結果が同じになることを確かめる"},
#   "処理": ["同じ語のひらがなとカタカナを比べる", "半角カナを全角にしてから変換されることを確かめる"],
#   "フィールド": {}
# }
class KanaCaseTests(unittest.TestCase):
    # 表記の違いで結果が変わらないことを確かめるテストクラス

    # {
    #   "責務": {"test_hiragana_and_katakana_give_same_result": "ひらがなとカタカナの同じ語が同じローマ字になることを確かめる"},
    #   "処理": ["ひらがなとカタカナの組を変換する", "両方の結果が同じで期待値と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hiragana_and_katakana_give_same_result(self):
        # 規則の代表語ごとに、ひらがな・カタカナの結果を比べる
        pairs = [
            ("らーめん", "ラーメン", "raamen"),
            ("きって", "キッテ", "kitte"),
            ("かんい", "カンイ", "kan'i"),
            ("がっこう", "ガッコウ", "gakkou"),
            ("しゃしん", "シャシン", "shashin"),
            ("ほんや", "ホンヤ", "hon'ya"),
            ("おねえさーん", "オネエサーン", "oneesaan"),
            ("ぱぴぷぺぽ", "パピプペポ", "papipupepo"),
        ]
        for hiragana, katakana, expected in pairs:
            with self.subTest(text=hiragana):
                self.assertEqual(kr.to_romaji(hiragana), expected)
                self.assertEqual(kr.to_romaji(katakana), expected)

    # {
    #   "責務": {"test_halfwidth_katakana_is_converted_after_fullwidth": "半角カナが全角にしてから変換されることを確かめる"},
    #   "処理": ["濁点付きの半角カナを変換する", "長音の半角記号を変換する", "拗音の半角カナを変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_halfwidth_katakana_is_converted_after_fullwidth(self):
        # 半角の濁点・長音記号・拗音を含む語を確かめる
        self.assertEqual(kr.to_romaji("ｶﾞｷﾞｸﾞ"), "gagigu")
        self.assertEqual(kr.to_romaji("ﾗｰﾒﾝ"), "raamen")
        self.assertEqual(kr.to_romaji("ｷｬﾝ"), "kyan")


# {
#   "責務": {"PassThroughTests": "漢字・英数字・記号がそのまま残り、型の誤りを検出することを確かめる"},
#   "処理": ["漢字・英字・数字・記号が残ることを確かめる", "空文字列と型の誤りを確かめる"],
#   "フィールド": {}
# }
class PassThroughTests(unittest.TestCase):
    # 変換しない文字を残す規則と、入力の検査をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_kanji_ascii_and_symbols_are_kept": "漢字・英字・数字・記号は変換されずにそのまま残ることを確かめる"},
    #   "処理": ["漢字だけの語を変換する", "かなと英字が混ざった語を変換する", "記号や数字を含む語を変換する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kanji_ascii_and_symbols_are_kept(self):
        # 漢字・英字・数字・記号は元の文字のまま残る
        self.assertEqual(kr.to_romaji("東京"), "東京")
        self.assertEqual(kr.to_romaji("東京タワー"), "東京tawaa")
        self.assertEqual(kr.to_romaji("abc123!?"), "abc123!?")
        self.assertEqual(kr.to_romaji("Python版です"), "Python版desu")

    # {
    #   "責務": {"test_empty_string": "空文字列は空文字列になることを確かめる"},
    #   "処理": ["空文字列を変換する", "結果が空文字列か比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_string(self):
        # 入力が無ければ出力も無い
        self.assertEqual(kr.to_romaji(""), "")

    # {
    #   "責務": {"test_non_str_raises_type_error": "str 以外の値で TypeError が送出されることを確かめる"},
    #   "処理": ["None と数値を渡す", "TypeError が送出されるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_raises_type_error(self):
        # 型の誤りは早い段階で知らせる
        with self.assertRaises(TypeError):
            kr.to_romaji(None)
        with self.assertRaises(TypeError):
            kr.to_romaji(1)

    # {
    #   "責務": {"test_japanese_alias_is_same_function": "日本語の別名が to_romaji と同じ結果になることを確かめる"},
    #   "処理": ["別名が to_romaji と同じ関数か確かめる", "別名で変換した結果を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_japanese_alias_is_same_function(self):
        # 別名は関数の本体を共有しているため、結果も同じになる
        self.assertIs(alias.ローマ字に変換, kr.to_romaji)
        self.assertEqual(alias.ローマ字に変換("ラーメン"), "raamen")


if __name__ == "__main__":
    unittest.main()
