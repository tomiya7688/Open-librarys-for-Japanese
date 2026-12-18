# kanji_numeral の単体テストです。
# 実行: cd Python/original/kanji_numeral && python3 -m unittest test_kanji_numeral -v

import unittest

from kanji_numeral import MAX_VALUE, to_arabic, to_daiji, to_kanji


# {
#   "責務": { "KanjiNumeralTest": "to_kanji・to_arabic・to_daiji の変換結果と例外を確かめる" },
#   "処理": ["境目の数字を漢数字・大字に変換して比べる", "往復変換で元に戻ることを確かめる", "範囲外と不正な入力でエラーになることを確かめる"]
# }
class KanjiNumeralTest(unittest.TestCase):

    # {
    #   "責務": { "test_boundary_to_kanji": "境目の数字が正しい漢数字になることを確かめる" },
    #   "処理": ["0・1・10・100・1000などを変換して比べる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["一の位の一は省略せず、十・百・千の位の一は省略する"]
    # }
    def test_boundary_to_kanji(self):
        cases = {
            0: "零",
            1: "一",
            2: "二",
            10: "十",
            11: "十一",
            20: "二十",
            100: "百",
            101: "百一",
            110: "百十",
            1000: "千",
            1001: "千一",
            1010: "千十",
            1234: "千二百三十四",
            10000: "一万",
            10001: "一万一",
            10010: "一万十",
            100000: "十万",
            10**8: "一億",
            10**12: "一兆",
            MAX_VALUE: "九千九百九十九兆九千九百九十九億九千九百九十九万九千九百九十九",
        }
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(to_kanji(number), expected)

    # {
    #   "責務": { "test_negative_to_kanji": "負の数に負の符号が付くことを確かめる" },
    #   "処理": ["-1・-1234を変換して比べる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["絶対値の範囲は正の数と同じ"]
    # }
    def test_negative_to_kanji(self):
        self.assertEqual(to_kanji(-1), "負一")
        self.assertEqual(to_kanji(-1234), "負千二百三十四")

    # {
    #   "責務": { "test_boundary_to_daiji": "境目の数字が正しい大字になることを確かめる" },
    #   "処理": ["0・1・10・1234・1万などを変換して比べる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["大字では壱・拾・佰・阡も省略しない", "万は萬と書く"]
    # }
    def test_boundary_to_daiji(self):
        cases = {
            0: "零",
            1: "壱",
            10: "壱拾",
            100: "壱佰",
            1000: "壱阡",
            1234: "壱阡弐佰参拾肆",
            10000: "壱萬",
            10**8: "壱億",
            10**12: "壱兆",
            MAX_VALUE: "玖阡玖佰玖拾玖兆玖阡玖佰玖拾玖億玖阡玖佰玖拾玖萬玖阡玖佰玖拾玖",
        }
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(to_daiji(number), expected)

    # {
    #   "責務": { "test_to_arabic_basic": "漢数字の文字列が正しい整数になることを確かめる" },
    #   "処理": ["境目の漢数字を整数に変換して比べる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["「一十」「一百」のように一を付けた書き方も受け付ける"]
    # }
    def test_to_arabic_basic(self):
        cases = {
            "零": 0,
            "〇": 0,
            "一": 1,
            "十": 10,
            "一十": 10,
            "十一": 11,
            "百": 100,
            "一百": 100,
            "千": 1000,
            "千二百三十四": 1234,
            "一万": 10000,
            "一万一": 10001,
            "十万": 100000,
            "一億": 10**8,
            "一兆": 10**12,
            "九千九百九十九兆九千九百九十九億九千九百九十九万九千九百九十九": MAX_VALUE,
            "負千二百三十四": -1234,
            "負零": 0,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(to_arabic(text), expected)

    # {
    #   "責務": { "test_zero_placeholder": "二百〇五と二百零五の両方が205になることを確かめる" },
    #   "処理": ["〇を使う形と零を使う形を変換して比べる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["〇と零は、どちらも位の空きとして使える"]
    # }
    def test_zero_placeholder(self):
        self.assertEqual(to_arabic("二百〇五"), 205)
        self.assertEqual(to_arabic("二百零五"), 205)
        self.assertEqual(to_arabic("千〇一"), 1001)
        self.assertEqual(to_arabic("千零一"), 1001)

    # {
    #   "責務": { "test_round_trip": "数字から漢数字へ、また数字へ戻しても元の値になることを確かめる" },
    #   "処理": ["境目と代表的な値を往復変換する", "負の数も往復変換する"],
    #   "引数": {},
    #   "戻り値": {},
    #   "補足": ["大字は算用数字への変換の入力に使えないため、往復は漢数字で確かめる"]
    # }
    def test_round_trip(self):
        values = [0, 1, 9, 10, 11, 99, 100, 101, 999, 1000, 1001, 1010, 1100, 9999,
                  10000, 10001, 10010, 99999, 100000, 10**8 - 1, 10**8, 10**8 + 1,
                  10**12 - 1, 10**12, 10**12 + 10**8 + 10**4 + 1, MAX_VALUE, -1, -10**8]
        for number in values:
            with self.subTest(number=number):
                self.assertEqual(to_arabic(to_kanji(number)), number)

    # {
    #   "責務": { "test_round_trip_all_small": "0から9999までの全ての数が往復変換で戻ることを確かめる" },
    #   "処理": ["0から9999まで漢数字にして算用数字に戻し、元の値と比べる"],
    #   "引数": {},
    #   "戻り値": {}
    # }
    def test_round_trip_all_small(self):
        for number in range(10000):
            with self.subTest(number=number):
                self.assertEqual(to_arabic(to_kanji(number)), number)

    # {
    #   "責務": { "test_range_error": "範囲外の整数がValueErrorになることを確かめる" },
    #   "処理": ["上限を1つ超える値と、絶対値が大きすぎる負の値で例外を確かめる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "エラー": { "ValueError": "範囲外の値はエラーになる" }
    # }
    def test_range_error(self):
        for number in (MAX_VALUE + 1, -MAX_VALUE - 1, 10**20):
            with self.subTest(number=number):
                with self.assertRaises(ValueError):
                    to_kanji(number)
                with self.assertRaises(ValueError):
                    to_daiji(number)

    # {
    #   "責務": { "test_type_error": "整数ではない入力がTypeErrorになることを確かめる" },
    #   "処理": ["小数・文字列・boolを渡して例外を確かめる", "文字列ではない値をto_arabicに渡して例外を確かめる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "エラー": { "TypeError": "整数でない、または文字列でない入力はエラーになる" }
    # }
    def test_type_error(self):
        for value in (1.5, "1", True, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    to_kanji(value)
                with self.assertRaises(TypeError):
                    to_daiji(value)
        with self.assertRaises(TypeError):
            to_arabic(12)

    # {
    #   "責務": { "test_invalid_text": "不正な漢数字の文字列がValueErrorになることを確かめる" },
    #   "処理": ["空・未知の文字・並びの誤り・単位の順序の誤り・範囲外の表記を変換して例外を確かめる"],
    #   "引数": {},
    #   "戻り値": {},
    #   "エラー": { "ValueError": "不正な文字列はエラーになる" }
    # }
    def test_invalid_text(self):
        invalid = [
            "",
            "負",
            "abc",
            "12",
            "一二",
            "十十",
            "千千",
            "百千",
            "一〇",
            "二百〇",
            "二千〇〇五",
            "一万億",
            "一億億",
            "万",
            "億",
            "兆",
            "一億兆",
            "壱",
            " 一",
            "一 ",
        ]
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    to_arabic(text)


if __name__ == "__main__":
    unittest.main()
