"""jp_postal の unittest。表記ゆれの同値・不正な桁数と英字・000-0000 の扱いを確かめる。"""

import unittest

import jp_postal as jp
import 日本語 as alias


# {
#   "責務": {"NormalizeTests": "normalize が表記ゆれを 7 桁の半角数字にそろえ、不正な入力を ValueError にすることを確かめる"},
#   "処理": ["〒・全角・ハイフン有無で同じ結果になるか確かめる", "空白の除去を確かめる", "不正な入力で ValueError になるか確かめる"],
#   "フィールド": {}
# }
class NormalizeTests(unittest.TestCase):
    # 正規化の検査をまとめるテストクラス

    # {
    #   "責務": {"test_equivalent_forms_give_same_digits": "〒・全角・ハイフン有無の表記が同じ 7 桁になることを確かめる"},
    #   "処理": ["同じ番号の複数の表記を並べる", "normalize の結果が 1234567 になるか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_equivalent_forms_give_same_digits(self):
        # 同じ郵便番号を表す入力を並べる
        forms = ["123-4567", "1234567", "〒123-4567", "〒1234567", "１２３－４５６７", "〒１２３４５６７", "１２３4567"]
        for text in forms:
            with self.subTest(text=text):
                self.assertEqual(jp.normalize(text), "1234567")

    # {
    #   "責務": {"test_hyphen_variants_are_removed": "ハイフン類（－ ー ‐ ―）が取り除かれることを確かめる"},
    #   "処理": ["各種ハイフンを挟んだ入力を並べる", "normalize の結果が 1234567 になるか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hyphen_variants_are_removed(self):
        # 半角・全角・長音・ダッシュ類のハイフンを挟む
        for hyphen in ["-", "－", "ー", "‐", "―"]:
            with self.subTest(hyphen=hyphen):
                self.assertEqual(jp.normalize("123" + hyphen + "4567"), "1234567")

    # {
    #   "責務": {"test_spaces_are_removed": "半角と全角の空白が取り除かれることを確かめる"},
    #   "処理": ["空白を含む入力を並べる", "normalize の結果が 1234567 になるか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_spaces_are_removed(self):
        # 前後と途中に半角・全角の空白を入れる
        for text in [" 123-4567 ", "〒 123-4567", "123\u30004567", "\t1234567\n"]:
            with self.subTest(text=text):
                self.assertEqual(jp.normalize(text), "1234567")

    # {
    #   "責務": {"test_wrong_length_raises": "6 桁・8 桁・空文字が ValueError になることを確かめる"},
    #   "処理": ["桁数の違う入力を並べる", "normalize が ValueError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_wrong_length_raises(self):
        # 6 桁・8 桁・空文字・記号だけの入力を並べる
        for text in ["123456", "123-456", "12345678", "〒12345678", "", "〒", "---"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    jp.normalize(text)

    # {
    #   "責務": {"test_letters_raise": "英字を含む入力が ValueError になることを確かめる"},
    #   "処理": ["英字を含む入力を並べる", "normalize が ValueError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_letters_raise(self):
        # 半角の英字・全角の英字・英字の混じる入力を並べる
        for text in ["12345AB", "ABC-DEFG", "ＡＢＣ1234567", "123-456a"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    jp.normalize(text)

    # {
    #   "責務": {"test_non_string_raises_type_error": "str 以外の入力が TypeError になることを確かめる"},
    #   "処理": ["None・整数・バイト列を並べる", "normalize が TypeError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_string_raises_type_error(self):
        # str 以外の型を並べる
        for value in [None, 1234567, b"1234567"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jp.normalize(value)


# {
#   "責務": {"IsValidTests": "is_valid が妥当な番号を True、不正な番号と 000-0000 を False にすることを確かめる"},
#   "処理": ["妥当な番号の表記ゆれを確かめる", "不正な桁数・英字を確かめる", "000-0000 を確かめる", "str 以外の型を確かめる"],
#   "フィールド": {}
# }
class IsValidTests(unittest.TestCase):
    # 妥当性の検査をまとめるテストクラス

    # {
    #   "責務": {"test_valid_forms_return_true": "〒・全角・ハイフン有無の妥当な表記が True になることを確かめる"},
    #   "処理": ["妥当な番号の表記を並べる", "is_valid が True を返すか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_valid_forms_return_true(self):
        # 妥当な郵便番号の表記を並べる
        for text in ["123-4567", "1234567", "〒123-4567", "１２３－４５６７", "100-0001", "0010001"]:
            with self.subTest(text=text):
                self.assertTrue(jp.is_valid(text))

    # {
    #   "責務": {"test_wrong_length_and_letters_return_false": "6 桁・8 桁・英字を含む入力が False になることを確かめる"},
    #   "処理": ["不正な入力を並べる", "is_valid が False を返すか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_wrong_length_and_letters_return_false(self):
        # 6 桁・8 桁・英字・空文字を並べる
        for text in ["123456", "123-456", "12345678", "〒12345678", "12345AB", "ＡＢＣ1234567", ""]:
            with self.subTest(text=text):
                self.assertFalse(jp.is_valid(text))

    # {
    #   "責務": {"test_all_zero_is_not_valid": "000-0000 などの全て 0 の番号が妥当にならないことを確かめる"},
    #   "処理": ["全て 0 の表記を並べる", "is_valid が False を返すか確かめる", "normalize では 0000000 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_all_zero_is_not_valid(self):
        # 全て 0 の表記を並べる
        for text in ["000-0000", "0000000", "〒000-0000", "０００－００００"]:
            with self.subTest(text=text):
                self.assertFalse(jp.is_valid(text))
                self.assertEqual(jp.normalize(text), "0000000")

    # {
    #   "責務": {"test_non_string_raises_type_error": "str 以外の入力が TypeError になることを確かめる"},
    #   "処理": ["None・整数を並べる", "is_valid が TypeError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_string_raises_type_error(self):
        # str 以外の型を並べる
        for value in [None, 1234567]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jp.is_valid(value)


# {
#   "責務": {"FormatPostalTests": "format_postal が「123-4567」の形を作り、整形できない入力を ValueError にすることを確かめる"},
#   "処理": ["表記ゆれが同じ形になるか確かめる", "不正な入力で ValueError になるか確かめる", "000-0000 で ValueError になるか確かめる", "str 以外の型を確かめる"],
#   "フィールド": {}
# }
class FormatPostalTests(unittest.TestCase):
    # 表記の整形の検査をまとめるテストクラス

    # {
    #   "責務": {"test_formats_to_hyphenated_form": "どの表記でも「123-4567」の形になることを確かめる"},
    #   "処理": ["同じ番号の複数の表記を並べる", "format_postal の結果が 123-4567 になるか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_formats_to_hyphenated_form(self):
        # 同じ郵便番号を表す入力を並べる
        forms = ["123-4567", "1234567", "〒123-4567", "〒1234567", "１２３－４５６７", "〒１２３４５６７"]
        for text in forms:
            with self.subTest(text=text):
                self.assertEqual(jp.format_postal(text), "123-4567")

    # {
    #   "責務": {"test_invalid_raises_value_error": "桁数違い・英字・000-0000 で ValueError になることを確かめる"},
    #   "処理": ["不正な入力を並べる", "format_postal が ValueError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_invalid_raises_value_error(self):
        # 6 桁・8 桁・英字・全て 0 の番号を並べる
        for text in ["123456", "12345678", "12345AB", "000-0000", ""]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    jp.format_postal(text)

    # {
    #   "責務": {"test_non_string_raises_type_error": "str 以外の入力が TypeError になることを確かめる"},
    #   "処理": ["None・整数を並べる", "format_postal が TypeError を送出するか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_string_raises_type_error(self):
        # str 以外の型を並べる
        for value in [None, 1234567]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jp.format_postal(value)


# {
#   "責務": {"AliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["別名と英語名の関数オブジェクトを比べる", "別名で結果が同じになるか確かめる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 日本語別名の検査をまとめるテストクラス

    # {
    #   "責務": {"test_aliases_are_same_functions": "日本語の別名が同じ関数オブジェクトであることを確かめる"},
    #   "処理": ["正規化・妥当か・郵便番号表記を英語名と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_functions(self):
        # 別名と英語名の対応を比べる
        self.assertIs(alias.正規化, jp.normalize)
        self.assertIs(alias.妥当か, jp.is_valid)
        self.assertIs(alias.郵便番号表記, jp.format_postal)

    # {
    #   "責務": {"test_aliases_give_same_results": "日本語の別名で同じ結果が得られることを確かめる"},
    #   "処理": ["別名で正規化・判定・整形を実行する", "期待する結果と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_give_same_results(self):
        # 別名で各関数を呼ぶ
        self.assertEqual(alias.正規化("〒123-4567"), "1234567")
        self.assertTrue(alias.妥当か("123-4567"))
        self.assertFalse(alias.妥当か("000-0000"))
        self.assertEqual(alias.郵便番号表記("1234567"), "123-4567")


if __name__ == "__main__":
    unittest.main()
