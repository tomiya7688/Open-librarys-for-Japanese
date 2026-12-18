"""yen_format の unittest。表記の規則、解析の規則、往復、不正入力の例外を確かめる。"""

import unittest
from decimal import Decimal

import yen_format as yf
import 日本語 as alias


# {
#   "責務": {"FormatYenTests": "format_yen の表記規則と型の検査を確かめる"},
#   "処理": ["0・1 桁・3 桁の境目・負数・大きい値を表記する", "bool・小数・文字列などを TypeError にする"],
#   "フィールド": {}
# }
class FormatYenTests(unittest.TestCase):
    # 金額の表記を確かめるテストクラス

    # {
    #   "責務": {"test_zero": "0 が「0円」になることを確かめる"},
    #   "処理": ["0 を表記する", "期待値の「0円」と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_zero(self):
        # 0 は区切りも負号もなく「0円」になる
        self.assertEqual(yf.format_yen(0), "0円")

    # {
    #   "責務": {"test_one_digit": "1 桁の値が区切りなしで表記されることを確かめる"},
    #   "処理": ["1 と 9 を表記する", "区切りが付かないことを比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_one_digit(self):
        # 1 桁の値は区切りを付けない
        self.assertEqual(yf.format_yen(1), "1円")
        self.assertEqual(yf.format_yen(9), "9円")

    # {
    #   "責務": {"test_three_digit_boundary": "3 桁の境目で区切りが付くことを確かめる"},
    #   "処理": ["99 と 100 を表記する", "999 と 1000 を表記する", "999999 と 1000000 を表記する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_three_digit_boundary(self):
        # 区切りが付き始める位置（1000 など）を確かめる
        cases = {
            99: "99円",
            100: "100円",
            999: "999円",
            1000: "1,000円",
            999999: "999,999円",
            1000000: "1,000,000円",
        }
        for amount, expected in cases.items():
            with self.subTest(amount=amount):
                self.assertEqual(yf.format_yen(amount), expected)

    # {
    #   "責務": {"test_negative": "負数が半角の「-」付きで表記されることを確かめる"},
    #   "処理": ["-1 と -1234 と -1000000 を表記する", "半角マイナスと区切りを比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_negative(self):
        # 負数は先頭に半角の「-」を付け、絶対値の部分は正数と同じ形にする
        self.assertEqual(yf.format_yen(-1), "-1円")
        self.assertEqual(yf.format_yen(-1234), "-1,234円")
        self.assertEqual(yf.format_yen(-1000000), "-1,000,000円")

    # {
    #   "責務": {"test_large": "大きい値が区切り付きで表記されることを確かめる"},
    #   "処理": ["兆の単位の値を表記する", "10 の 30 乗を表記する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_large(self):
        # 桁数の上限を持たないことを確かめる
        self.assertEqual(yf.format_yen(1234567890123), "1,234,567,890,123円")
        self.assertEqual(yf.format_yen(10 ** 30), "1,000,000,000,000,000,000,000,000,000,000円")

    # {
    #   "責務": {"test_type_error": "整数以外の値が TypeError になることを確かめる"},
    #   "処理": ["bool・小数・浮動小数点・文字列・None・Decimal を渡す", "TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_error(self):
        # 金額は int だけを受け付ける（bool は int の一種だが除外する）
        for value in [True, False, 1.0, 1.5, "1234", None, Decimal("1")]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    yf.format_yen(value)


# {
#   "責務": {"ParseYenTests": "parse_yen の解析規則と同値になる表記を確かめる"},
#   "処理": ["基本の表記を解析する", "¥・全角・カンマ・空白の有無で同じ値になることを確かめる"],
#   "フィールド": {}
# }
class ParseYenTests(unittest.TestCase):
    # 円表記の解析を確かめるテストクラス

    # {
    #   "責務": {"test_plain": "基本の表記が整数になることを確かめる"},
    #   "処理": ["区切り付きの「円」表記を解析する", "「円」なしと 0 を解析する", "負数を解析する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_plain(self):
        # 基本の形を整数に戻す
        self.assertEqual(yf.parse_yen("1,234円"), 1234)
        self.assertEqual(yf.parse_yen("1234"), 1234)
        self.assertEqual(yf.parse_yen("0円"), 0)
        self.assertEqual(yf.parse_yen("-1,234円"), -1234)

    # {
    #   "責務": {"test_yen_mark": "先頭の¥・￥の有無で同じ値になることを確かめる"},
    #   "処理": ["全角と半角の¥を付けて解析する", "負数と組み合わせて解析する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_yen_mark(self):
        # 全角の￥と半角の¥はどちらも先頭に置ける
        self.assertEqual(yf.parse_yen("￥1,234"), 1234)
        self.assertEqual(yf.parse_yen("¥1,234"), 1234)
        self.assertEqual(yf.parse_yen("￥1,234円"), 1234)
        self.assertEqual(yf.parse_yen("-¥1,234"), -1234)

    # {
    #   "責務": {"test_fullwidth_and_spaces": "全角数字・全角マイナス・空白があっても同じ値になることを確かめる"},
    #   "処理": ["全角数字と全角のカンマを含む表記を解析する", "全角マイナスと各種ダッシュを解析する", "半角・全角の空白を含む表記を解析する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_fullwidth_and_spaces(self):
        # 全角数字・全角のカンマ・全角マイナス類・空白は同じ金額として扱う
        self.assertEqual(yf.parse_yen("１，２３４円"), 1234)
        self.assertEqual(yf.parse_yen("１,２３４円"), 1234)
        self.assertEqual(yf.parse_yen("－1,234円"), -1234)
        self.assertEqual(yf.parse_yen("−1,234円"), -1234)
        self.assertEqual(yf.parse_yen("‐1,234円"), -1234)
        self.assertEqual(yf.parse_yen(" 1 234 円 "), 1234)
        self.assertEqual(yf.parse_yen("\u30001,234円\u3000"), 1234)

    # {
    #   "責務": {"test_equivalent_forms": "同じ金額を表す複数の表記が同じ値になることを確かめる"},
    #   "処理": ["同じ金額の表記の組を並べる", "それぞれを解析して同じ値になることを比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_equivalent_forms(self):
        # 表記の違いだけで値が変わらないことを確かめる
        groups = [
            ["1234", "1,234円", "￥1,234", "¥1,234円", "１，２３４円", " 1,234 円"],
            ["-1234", "-1,234円", "－1,234円", "-¥1,234", "−１，２３４円"],
        ]
        for forms in groups:
            expected = yf.parse_yen(forms[0])
            for form in forms:
                with self.subTest(form=form):
                    self.assertEqual(yf.parse_yen(form), expected)


# {
#   "責務": {"RoundTripTests": "format_yen と parse_yen が往復して元の値に戻ることを確かめる"},
#   "処理": ["代表的な値を表記してから解析する", "解析した値を表記し直して同じ文字列になることを確かめる"],
#   "フィールド": {}
# }
class RoundTripTests(unittest.TestCase):
    # 表記と解析の往復を確かめるテストクラス

    # {
    #   "責務": {"test_round_trip": "代表的な整数が往復して元に戻ることを確かめる"},
    #   "処理": ["0・境目の値・負数・大きい値を表記する", "表記を解析して元の値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_round_trip(self):
        # 表記してから解析すると元の整数に戻る
        values = [0, 1, 9, 10, 99, 100, 999, 1000, 999999, 1000000, -1, -1234, 10 ** 18, -(10 ** 18)]
        for value in values:
            with self.subTest(value=value):
                self.assertEqual(yf.parse_yen(yf.format_yen(value)), value)

    # {
    #   "責務": {"test_round_trip_text": "表記の文字列を解析してから表記し直すと同じになることを確かめる"},
    #   "処理": ["表記を解析する", "解析した値を表記し直す", "元の表記と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_round_trip_text(self):
        # 整形済みの表記は解析と表記を繰り返しても変わらない
        for text in ["0円", "1,234円", "-1,234,567円"]:
            with self.subTest(text=text):
                self.assertEqual(yf.format_yen(yf.parse_yen(text)), text)


# {
#   "責務": {"ParseYenErrorTests": "読めない入力と型の誤りが例外になることを確かめる"},
#   "処理": ["小数・不正な文字・空の入力で ValueError になることを確かめる", "文字列以外で TypeError になることを確かめる"],
#   "フィールド": {}
# }
class ParseYenErrorTests(unittest.TestCase):
    # 解析の例外を確かめるテストクラス

    # {
    #   "責務": {"test_value_error": "読めない文字列が ValueError になることを確かめる"},
    #   "処理": ["空文字・「円」だけ・¥だけを解析する", "小数・英字・不正な並びを解析する", "¥を 2 個以上含む表記を解析する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_value_error(self):
        # 数字として読めない入力と、円記号が 2 個以上の入力は ValueError にする（小数も含む）
        for text in ["", " ", "円", "¥", "￥円", "abc", "1.5円", "1,234.5円", "12円34", "1e3", "--1234", "１２ab", "1,234円円",
                     "¥¥1234", "￥￥1234", "¥-¥1234", "￥-￥1234", "-¥¥1234"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    yf.parse_yen(text)

    # {
    #   "責務": {"test_type_error": "文字列以外が TypeError になることを確かめる"},
    #   "処理": ["None・整数・小数・bytes・bool を渡す", "TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_error(self):
        # 解析は str だけを受け付ける
        for value in [None, 1234, 1234.0, b"1234", True]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    yf.parse_yen(value)


# {
#   "責務": {"AliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["円表記が format_yen と同じ関数か比べる", "円を解析が parse_yen と同じ関数か比べる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 日本語の別名を確かめるテストクラス

    # {
    #   "責務": {"test_alias_identity": "別名が同じ関数オブジェクトであることを確かめる"},
    #   "処理": ["円表記を英語名の関数と比べる", "円を解析を英語名の関数と比べる", "別名で表記と解析の結果を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_identity(self):
        # 別名は英語名と同じ関数を指す
        self.assertIs(alias.円表記, yf.format_yen)
        self.assertIs(alias.円を解析, yf.parse_yen)
        self.assertEqual(alias.円表記(-1234), "-1,234円")
        self.assertEqual(alias.円を解析("￥1,234"), 1234)


if __name__ == "__main__":
    unittest.main()
