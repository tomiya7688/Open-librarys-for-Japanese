"""jp_phone の unittest。桁数の境目、表記ゆれの同値、不正入力を確かめる。"""

import unittest

import jp_phone as jp
import 日本語 as alias


# {
#   "責務": {"NormalizeTests": "正規化で全角数字・ハイフン・空白・+81 表記が数字の国内表記に戻ることを確かめる"},
#   "処理": ["全角数字とハイフン類を取り除く", "空白を取り除く", "+81 と 81 を 0 に置き換える"],
#   "フィールド": {}
# }
class NormalizeTests(unittest.TestCase):
    # 正規化の検査をまとめるテストクラス

    # {
    #   "責務": {"test_removes_hyphens_and_spaces": "ハイフン類と半角・全角の空白が取り除かれることを確かめる"},
    #   "処理": ["ハイフン類と空白を含む文字列を正規化する", "数字だけの結果と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_removes_hyphens_and_spaces(self):
        # 各種のハイフン類と空白を含む入力を確かめる
        for text in ["03-1234-5678", "03－1234－5678", "03ー1234ー5678", "03‐1234‐5678", "03―1234―5678", "03 1234\u30005678", " 0312345678 "]:
            with self.subTest(text=text):
                self.assertEqual(jp.normalize(text), "0312345678")

    # {
    #   "責務": {"test_converts_fullwidth_digits": "全角数字が半角数字になることを確かめる"},
    #   "処理": ["全角数字だけの入力を正規化する", "半角数字の結果と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_converts_fullwidth_digits(self):
        # 全角数字の 0〜9 をすべて確かめる
        self.assertEqual(jp.normalize("０３１２３４５６７８"), "0312345678")

    # {
    #   "責務": {"test_international_becomes_domestic": "+81 と 81 で始まる表記が先頭 0 の国内表記になることを確かめる"},
    #   "処理": ["+81 表記を正規化する", "81 表記を正規化する", "先頭が 0 になるか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_international_becomes_domestic(self):
        # +81 と 81 の両方、ハイフンや全角の有無を含めて確かめる
        self.assertEqual(jp.normalize("+81-3-1234-5678"), "0312345678")
        self.assertEqual(jp.normalize("+81312345678"), "0312345678")
        self.assertEqual(jp.normalize("81-3-1234-5678"), "0312345678")
        self.assertEqual(jp.normalize("+81-90-1234-5678"), "09012345678")

    # {
    #   "責務": {"test_keeps_non_digit_characters": "数字以外の文字は削除されず残ることを確かめる"},
    #   "処理": ["英字と記号を含む入力を正規化する", "残った文字をそのまま返すか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_keeps_non_digit_characters(self):
        # 数字以外は検査で弾くため、正規化では残す
        self.assertEqual(jp.normalize("03-12ab-5678"), "0312ab5678")
        self.assertEqual(jp.normalize("+1-3-1234"), "+131234")

    # {
    #   "責務": {"test_empty_string": "空文字の正規化は空文字になることを確かめる"},
    #   "処理": ["空文字を正規化する", "空文字と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_string(self):
        # 空文字は例外にならず、そのまま空文字を返す
        self.assertEqual(jp.normalize(""), "")


# {
#   "責務": {"ValidTests": "桁数と先頭の規則による妥当性の判定の境目を確かめる"},
#   "処理": ["携帯・固定・フリーダイヤルの桁数の境目を確かめる", "先頭が 0 でない場合を確かめる"],
#   "フィールド": {}
# }
class ValidTests(unittest.TestCase):
    # 妥当性判定の検査をまとめるテストクラス

    # {
    #   "責務": {"test_fixed_line_lengths": "固定電話の 9 桁・10 桁・11 桁・12 桁の境目を確かめる"},
    #   "処理": ["9 桁は無効と確かめる", "10 桁は有効と確かめる", "11 桁以上（非携帯）は無効と確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_fixed_line_lengths(self):
        # 固定電話は 10 桁のときだけ妥当
        self.assertFalse(jp.is_valid("031234567"))
        self.assertTrue(jp.is_valid("0312345678"))
        self.assertFalse(jp.is_valid("03123456789"))
        self.assertFalse(jp.is_valid("031234567890"))

    # {
    #   "責務": {"test_mobile_lengths": "携帯・PHS（070・080・090）の 9 桁・10 桁・11 桁・12 桁の境目を確かめる"},
    #   "処理": ["9 桁・10 桁は無効と確かめる", "11 桁は有効と確かめる", "12 桁は無効と確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_mobile_lengths(self):
        # 携帯・PHS は 11 桁のときだけ妥当
        for prefix in ["070", "080", "090"]:
            with self.subTest(prefix=prefix):
                self.assertFalse(jp.is_valid(prefix + "123456"))
                self.assertFalse(jp.is_valid(prefix + "1234567"))
                self.assertTrue(jp.is_valid(prefix + "12345678"))
                self.assertFalse(jp.is_valid(prefix + "123456789"))

    # {
    #   "責務": {"test_freedial_uses_length_only": "0120 のフリーダイヤルは桁数だけで判定され、0800 は 080 の規則（11 桁）で判定されることを確かめる"},
    #   "処理": ["10 桁の 0120 は有効と確かめる", "9 桁の 0120 は無効と確かめる", "0800 は 11 桁を有効、10 桁を無効と確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_freedial_uses_length_only(self):
        # 市外局番の実在は確かめず、桁数だけで妥当とする
        self.assertTrue(jp.is_valid("0120123456"))
        self.assertFalse(jp.is_valid("012012345"))
        # 0800 は先頭 3 桁が 080 のため、携帯・PHS と同じ 11 桁の規則で判定する
        self.assertTrue(jp.is_valid("08001234567"))
        self.assertFalse(jp.is_valid("0800123456"))

    # {
    #   "責務": {"test_must_start_with_zero": "先頭が 0 でない番号は無効になることを確かめる"},
    #   "処理": ["先頭が 3 の 10 桁を判定する", "先頭が 9 の 11 桁を判定する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_must_start_with_zero(self):
        # 国内表記は必ず 0 で始まる
        self.assertFalse(jp.is_valid("3123456789"))
        self.assertFalse(jp.is_valid("90123456789"))


# {
#   "責務": {"EquivalenceTests": "全角・ハイフンの有無・+81 表記が同じ判定と整形の結果になることを確かめる"},
#   "処理": ["表記ゆれの組を判定する", "表記ゆれの組を整形する"],
#   "フィールド": {}
# }
class EquivalenceTests(unittest.TestCase):
    # 表記ゆれの同値を検査するテストクラス

    # {
    #   "責務": {"test_same_result_for_all_notations": "表記が違っても同じ電話番号なら判定結果が同じになることを確かめる"},
    #   "処理": ["同じ番号の表記ゆれを並べる", "各表記の is_valid が True になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_result_for_all_notations(self):
        # 同じ番号の表記を並べ、どれも妥当と判定されることを確かめる
        for text in ["03-1234-5678", "0312345678", "０３－１２３４－５６７８", "+81-3-1234-5678", "+81312345678"]:
            with self.subTest(text=text):
                self.assertTrue(jp.is_valid(text))

    # {
    #   "責務": {"test_same_domestic_format": "表記が違っても国内表記の整形結果が同じになることを確かめる"},
    #   "処理": ["同じ番号の表記ゆれを format_domestic に渡す", "03-1234-5678 と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_domestic_format(self):
        # 全角・ハイフン・+81 の表記が同じ国内表記になることを確かめる
        for text in ["03-1234-5678", "0312345678", "０３１２３４５６７８", "+81-3-1234-5678", "+81 3 1234 5678"]:
            with self.subTest(text=text):
                self.assertEqual(jp.format_domestic(text), "03-1234-5678")

    # {
    #   "責務": {"test_same_international_format": "表記が違っても国際表記の整形結果が同じになることを確かめる"},
    #   "処理": ["同じ番号の表記ゆれを format_international に渡す", "+81-3-1234-5678 と一致するか比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_international_format(self):
        # 国内表記・全角・ハイフンなしの入力が同じ国際表記になることを確かめる
        for text in ["03-1234-5678", "0312345678", "０３－１２３４－５６７８", "+81-3-1234-5678"]:
            with self.subTest(text=text):
                self.assertEqual(jp.format_international(text), "+81-3-1234-5678")


# {
#   "責務": {"FormatTests": "国内表記と国際表記の区切りの結果を確かめる"},
#   "処理": ["携帯と固定の国内表記を確かめる", "携帯と固定の国際表記を確かめる"],
#   "フィールド": {}
# }
class FormatTests(unittest.TestCase):
    # 整形の結果を検査するテストクラス

    # {
    #   "責務": {"test_format_domestic_examples": "国内表記が 10 桁は 2-4-4、11 桁は 3-4-4 で区切られることを確かめる"},
    #   "処理": ["固定電話の 10 桁を整形する", "携帯の 11 桁を整形する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_format_domestic_examples(self):
        # 桁数ごとの区切り位置を確かめる
        self.assertEqual(jp.format_domestic("0312345678"), "03-1234-5678")
        self.assertEqual(jp.format_domestic("09012345678"), "090-1234-5678")
        self.assertEqual(jp.format_domestic("0120123456"), "01-2012-3456")

    # {
    #   "責務": {"test_format_international_examples": "国際表記が先頭 0 を外して +81- を付けることを確かめる"},
    #   "処理": ["固定電話の国際表記を確かめる", "携帯の国際表記を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_format_international_examples(self):
        # 先頭の 0 だけが +81 に置き換わることを確かめる
        self.assertEqual(jp.format_international("0312345678"), "+81-3-1234-5678")
        self.assertEqual(jp.format_international("09012345678"), "+81-90-1234-5678")


# {
#   "責務": {"InvalidInputTests": "数字以外・空文字・文字列以外の入力の扱いを確かめる"},
#   "処理": ["数字以外が残る入力は is_valid が False と確かめる", "整形は ValueError と確かめる", "文字列以外は TypeError と確かめる"],
#   "フィールド": {}
# }
class InvalidInputTests(unittest.TestCase):
    # 不正入力の扱いを検査するテストクラス

    # {
    #   "責務": {"test_non_digit_is_invalid": "数字以外の文字が残る入力は妥当でないことを確かめる"},
    #   "処理": ["英字・記号・+ を含む入力を判定する", "すべて False になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_digit_is_invalid(self):
        # 数字以外が残れば、桁数が合っていても無効
        for text in ["03-12ab-5678", "0312345678x", "03(1234)5678", "+1-3-1234-5678", "0312345678.0"]:
            with self.subTest(text=text):
                self.assertFalse(jp.is_valid(text))

    # {
    #   "責務": {"test_empty_is_invalid": "空文字と空白だけの入力は妥当でないことを確かめる"},
    #   "処理": ["空文字を判定する", "空白だけの入力を判定する", "False になるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_is_invalid(self):
        # 空文字は例外ではなく False を返す
        self.assertFalse(jp.is_valid(""))
        self.assertFalse(jp.is_valid(" - "))

    # {
    #   "責務": {"test_format_raises_value_error": "妥当でない入力の整形は ValueError になることを確かめる"},
    #   "処理": ["不正な入力を format_domestic と format_international に渡す", "ValueError が送出されるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_format_raises_value_error(self):
        # 空文字・数字以外・桁数違いの入力は整形できない
        for text in ["", "03-12ab-5678", "031234567", "03123456789", "+1-3-1234-5678"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    jp.format_domestic(text)
                with self.assertRaises(ValueError):
                    jp.format_international(text)

    # {
    #   "責務": {"test_non_str_raises_type_error": "文字列以外の入力は TypeError になることを確かめる"},
    #   "処理": ["None・数・バイト列を各公開関数に渡す", "TypeError が送出されるか確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_str_raises_type_error(self):
        # すべての公開関数が文字列以外を拒否することを確かめる
        for value in [None, 3123456789, b"0312345678"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jp.normalize(value)
                with self.assertRaises(TypeError):
                    jp.is_valid(value)
                with self.assertRaises(TypeError):
                    jp.format_domestic(value)
                with self.assertRaises(TypeError):
                    jp.format_international(value)


# {
#   "責務": {"AliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["別名と英語名の関数オブジェクトが同じか比べる", "別名で結果が変わらないか確かめる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 日本語別名の検査をまとめるテストクラス

    # {
    #   "責務": {"test_aliases_are_same_functions": "日本語の別名が英語名と同じ関数オブジェクトであることを確かめる"},
    #   "処理": ["4 組の別名と英語名を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_functions(self):
        # 別名は同じ関数を指す（再実装ではない）
        self.assertIs(alias.正規化, jp.normalize)
        self.assertIs(alias.妥当か, jp.is_valid)
        self.assertIs(alias.国内表記, jp.format_domestic)
        self.assertIs(alias.国際表記, jp.format_international)

    # {
    #   "責務": {"test_alias_results": "日本語の別名でも同じ結果になることを確かめる"},
    #   "処理": ["別名で判定と整形をする", "期待する結果と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_results(self):
        # 別名経由の呼び出し結果を確かめる
        self.assertEqual(alias.正規化("＋81-90-1234-5678"), "09012345678")
        self.assertTrue(alias.妥当か("03-1234-5678"))
        self.assertEqual(alias.国内表記("0312345678"), "03-1234-5678")
        self.assertEqual(alias.国際表記("0312345678"), "+81-3-1234-5678")


if __name__ == "__main__":
    unittest.main()
