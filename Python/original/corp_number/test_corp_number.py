"""corp_number の unittest。検査数字の計算規則、入力の整理、エラーの扱いを確かめる。

正しい例は計算規則に従って求めた値だけを使う（実在する法人番号ではない）。
"""

import unittest

import corp_number as cn
import 日本語 as alias


# 計算規則に従う例。本体 12 桁と、規則から求めた検査数字（先頭の 1 桁）
_EXAMPLES = [
    ("123456789012", 2, "2123456789012"),
    ("000012010024", 1, "1000012010024"),
    ("000000000001", 7, "7000000000001"),
    ("100000000000", 8, "8100000000000"),
    ("999999999999", 9, "9999999999999"),
    ("000000000000", 9, "9000000000000"),
]


# {
#   "責務": {"CheckDigitTests": "検査数字の計算規則を確かめる"},
#   "処理": ["既知の例で検査数字を比べる", "検査数字の範囲と 0 にならないことを確かめる"],
#   "フィールド": {}
# }
class CheckDigitTests(unittest.TestCase):
    # check_digit の計算結果を確かめるテストクラス

    # {
    #   "責務": {"test_known_examples": "計算規則に従う例で検査数字が一致することを確かめる"},
    #   "処理": ["例の本体 12 桁で check_digit を呼ぶ", "規則から求めた検査数字と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_known_examples(self):
        for body, expected, _full in _EXAMPLES:
            with self.subTest(body=body):
                self.assertEqual(cn.check_digit(body), expected)

    # {
    #   "責務": {"test_range_is_one_to_nine": "検査数字が 1〜9 に収まり 0 にならないことを確かめる"},
    #   "処理": ["末尾の桁を変えた本体を複数作る", "それぞれの検査数字が 1〜9 か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_range_is_one_to_nine(self):
        for last in "0123456789":
            body = "12345678901" + last
            with self.subTest(body=body):
                value = cn.check_digit(body)
                self.assertIn(value, range(1, 10))

    # {
    #   "責務": {"test_returns_int": "検査数字が整数で返ることを確かめる"},
    #   "処理": ["例の本体で check_digit を呼ぶ", "戻り値の型が int か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_returns_int(self):
        self.assertIsInstance(cn.check_digit("123456789012"), int)


# {
#   "責務": {"IsValidTests": "13 桁の法人番号の妥当性判定を確かめる"},
#   "処理": ["正しい例を True にする", "検査数字を変えた例を False にする", "桁数と文字種の誤りを False にする"],
#   "フィールド": {}
# }
class IsValidTests(unittest.TestCase):
    # is_valid の判定を確かめるテストクラス

    # {
    #   "責務": {"test_valid_examples": "計算規則に従う例が True になることを確かめる"},
    #   "処理": ["例の 13 桁を is_valid に渡す", "True か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_valid_examples(self):
        for _body, _expected, full in _EXAMPLES:
            with self.subTest(full=full):
                self.assertTrue(cn.is_valid(full))

    # {
    #   "責務": {"test_wrong_check_digit_is_false": "検査数字を 1 桁変えると False になることを確かめる"},
    #   "処理": ["正しい例の先頭の桁を、ほかの 9 通りに変える", "すべて False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_wrong_check_digit_is_false(self):
        full = "2123456789012"
        for digit in "0123456789":
            if digit == "2":
                continue
            with self.subTest(digit=digit):
                self.assertFalse(cn.is_valid(digit + full[1:]))

    # {
    #   "責務": {"test_wrong_body_digit_is_false": "本体の 1 桁を変えると False になることを確かめる"},
    #   "処理": ["正しい例の末尾の桁を変える", "False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_wrong_body_digit_is_false(self):
        self.assertFalse(cn.is_valid("2123456789013"))
        self.assertFalse(cn.is_valid("2223456789012"))

    # {
    #   "責務": {"test_input_variants_are_same": "全角・ハイフン・空白・「T」付きが同じ結果になることを確かめる"},
    #   "処理": ["同じ番号の表記を複数作る", "normalize の結果と is_valid の結果が同じか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_input_variants_are_same(self):
        variants = [
            "T2123456789012",
            "t2123456789012",
            "Ｔ2123456789012",
            "ｔ２１２３４５６７８９０１２",
            "２１２３４５６７８９０１２",
            "2123-4567-89012",
            "2123－4567－89012",
            "2123‐4567―89012",
            "2 1 2 3 4 5 6 7 8 9 0 1 2",
            "2123\u30004567\u300089012",
            "T-2123 4567-89012",
        ]
        for text in variants:
            with self.subTest(text=text):
                self.assertEqual(cn.normalize(text), "2123456789012")
                self.assertTrue(cn.is_valid(text))

    # {
    #   "責務": {"test_wrong_length_is_false": "13 桁以外の入力が False になることを確かめる"},
    #   "処理": ["12 桁・14 桁・空文字・「T」だけを is_valid に渡す", "すべて False か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_wrong_length_is_false(self):
        for text in ["712345678901", "71234567890123", "", "T"]:
            with self.subTest(text=text):
                self.assertFalse(cn.is_valid(text))

    # {
    #   "責務": {"test_non_digit_is_false": "数字以外が残る入力が False になることを確かめる"},
    #   "処理": ["英字・記号・丸数字を含む入力を is_valid に渡す", "すべて False か確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_digit_is_false(self):
        for text in ["712345678901a", "7123456789012x", "①123456789012", "T T", "7/123456789012"]:
            with self.subTest(text=text):
                self.assertFalse(cn.is_valid(text))

    # {
    #   "責務": {"test_non_str_is_type_error": "文字列以外が TypeError になることを確かめる"},
    #   "処理": ["整数・None・バイト列を is_valid に渡す", "TypeError が出るか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_is_type_error(self):
        for value in [7123456789012, None, b"7123456789012"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    cn.is_valid(value)


# {
#   "責務": {"NormalizeAndErrorTests": "正規化と ValueError・TypeError の扱いを確かめる"},
#   "処理": ["数字だけの文字列にする", "数字以外で ValueError を出す", "文字列以外で TypeError を出す"],
#   "フィールド": {}
# }
class NormalizeAndErrorTests(unittest.TestCase):
    # normalize と check_digit の入力エラーを確かめるテストクラス

    # {
    #   "責務": {"test_normalize_removes_marks": "接頭辞・全角・ハイフン・空白を取り除くことを確かめる"},
    #   "処理": ["表記の違う入力を normalize に渡す", "数字だけの文字列になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_normalize_removes_marks(self):
        self.assertEqual(cn.normalize("T 1２3-4"), "1234")
        self.assertEqual(cn.normalize("ｔ－１２３"), "123")
        self.assertEqual(cn.normalize("T"), "")

    # {
    #   "責務": {"test_normalize_keeps_only_first_t": "「T」は先頭の 1 文字だけ取り除くことを確かめる"},
    #   "処理": ["途中や重なった「T」を含む入力を normalize に渡す", "ValueError になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_normalize_keeps_only_first_t(self):
        with self.assertRaises(ValueError):
            cn.normalize("TT123")
        with self.assertRaises(ValueError):
            cn.normalize("12T3")

    # {
    #   "責務": {"test_normalize_non_digit_is_value_error": "数字以外が残ると ValueError になることを確かめる"},
    #   "処理": ["英字・記号を含む入力を normalize に渡す", "ValueError が出るか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_normalize_non_digit_is_value_error(self):
        for text in ["12a", "1.2", "①2", "12/3"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    cn.normalize(text)

    # {
    #   "責務": {"test_check_digit_length_is_value_error": "桁数が 12 桁でないと ValueError になることを確かめる"},
    #   "処理": ["11 桁・13 桁を check_digit に渡す", "ValueError が出るか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_check_digit_length_is_value_error(self):
        for text in ["12345678901", "1234567890123"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    cn.check_digit(text)

    # {
    #   "責務": {"test_check_digit_non_digit_is_value_error": "数字以外が残ると ValueError になることを確かめる"},
    #   "処理": ["数字以外を含む 12 字を check_digit に渡す", "ValueError が出るか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_check_digit_non_digit_is_value_error(self):
        with self.assertRaises(ValueError):
            cn.check_digit("12345678901a")

    # {
    #   "責務": {"test_non_str_is_type_error": "文字列以外が TypeError になることを確かめる"},
    #   "処理": ["整数・None を check_digit と normalize に渡す", "TypeError が出るか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_is_type_error(self):
        for func in [cn.check_digit, cn.normalize]:
            for value in [123456789012, None]:
                with self.subTest(func=func.__name__, value=value):
                    with self.assertRaises(TypeError):
                        func(value)

    # {
    #   "責務": {"test_japanese_aliases": "日本語の別名が同じ関数を指すことを確かめる"},
    #   "処理": ["別名と英語名を比べる", "同じ結果になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_japanese_aliases(self):
        self.assertIs(alias.検査数字, cn.check_digit)
        self.assertIs(alias.妥当か, cn.is_valid)
        self.assertIs(alias.正規化, cn.normalize)
        self.assertEqual(alias.検査数字("123456789012"), 2)
        self.assertTrue(alias.妥当か("2123456789012"))
        self.assertEqual(alias.正規化("Ｔ７１２３"), "7123")


if __name__ == "__main__":
    unittest.main()
