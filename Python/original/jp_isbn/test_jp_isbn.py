"""jp_isbn の単体テスト（unittest）。

期待値は、設計書の計算の規則（ISBN-10 の重み 10〜2、ISBN-13 の重み 1・3）から手計算した値だけを書く。
既知の正しい ISBN として 0306406152、080442957X、9784873113364、9791090636071 などを使う。
"""

import unittest

from jp_isbn import is_japanese_isbn, is_valid_isbn, isbn13_check_digit, to_isbn10, to_isbn13
import 日本語

# 手計算で正しいと確かめた ISBN-10（ハイフンなし）
VALID_ISBN10 = ("0306406152", "080442957X", "4873113369", "0000000000")

# 手計算で正しいと確かめた ISBN-13（ハイフンなし）
VALID_ISBN13 = ("9780306406157", "9780804429573", "9784873113364", "9791090636071", "0000000000000")


class TestIsValidIsbn(unittest.TestCase):
    """is_valid_isbn の検査を確かめるテスト。"""

    def test_valid_isbn10(self):
        # 検査数字が数字の ISBN-10
        self.assertTrue(is_valid_isbn("0306406152"))
        self.assertTrue(is_valid_isbn("4873113369"))
        self.assertTrue(is_valid_isbn("0000000000"))

    def test_valid_isbn10_with_x(self):
        # 検査数字が X の ISBN-10（余り 1 の場合）
        self.assertTrue(is_valid_isbn("080442957X"))

    def test_valid_isbn13(self):
        # 正しい ISBN-13
        self.assertTrue(is_valid_isbn("9780306406157"))
        self.assertTrue(is_valid_isbn("9784873113364"))
        self.assertTrue(is_valid_isbn("9791090636071"))
        self.assertTrue(is_valid_isbn("0000000000000"))

    def test_check_digit_changed_is_invalid(self):
        # 検査数字を 1 つ変えた ISBN-10 は不正
        self.assertFalse(is_valid_isbn("0306406153"))
        self.assertFalse(is_valid_isbn("030640615X"))
        # 検査数字を 1 つ変えた ISBN-13 は不正
        self.assertFalse(is_valid_isbn("9780306406158"))
        self.assertFalse(is_valid_isbn("9784873113365"))

    def test_hyphen_and_space_are_removed(self):
        # ハイフンと空白を取り除いてから検査する
        self.assertTrue(is_valid_isbn("0-306-40615-2"))
        self.assertTrue(is_valid_isbn(" 4-87311-336-9 "))
        self.assertTrue(is_valid_isbn("978-0-8044-2957-3"))
        self.assertTrue(is_valid_isbn("978 4 87311 336 4"))

    def test_lowercase_x_is_accepted(self):
        # 英字の x は X に直して検査する
        self.assertTrue(is_valid_isbn("080442957x"))
        self.assertTrue(is_valid_isbn("080-442-957-x"))

    def test_wrong_length_is_invalid(self):
        # 桁数が 10 でも 13 でもなければ False（例外は投げない）
        self.assertFalse(is_valid_isbn(""))
        self.assertFalse(is_valid_isbn("123"))
        self.assertFalse(is_valid_isbn("030640615"))
        self.assertFalse(is_valid_isbn("030640615215"))
        self.assertFalse(is_valid_isbn("12345678901234"))

    def test_bad_characters_are_invalid(self):
        # X は ISBN-10 の最後の桁だけ許す
        self.assertFalse(is_valid_isbn("X306406152"))
        # ISBN-13 に X は使えない
        self.assertFalse(is_valid_isbn("978030640615X"))
        # 数字以外の文字を含む
        self.assertFalse(is_valid_isbn("030640615a"))

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            is_valid_isbn(None)
        with self.assertRaises(TypeError):
            is_valid_isbn(9780306406157)
        with self.assertRaises(TypeError):
            is_valid_isbn(b"0306406152")


class TestIsbn13CheckDigit(unittest.TestCase):
    """isbn13_check_digit の計算を確かめるテスト。"""

    def test_known_check_digits(self):
        # 978030640615 の検査数字は 7
        self.assertEqual(isbn13_check_digit("978030640615"), 7)
        # 978080442957 の検査数字は 3
        self.assertEqual(isbn13_check_digit("978080442957"), 3)
        # 978487311336 の検査数字は 4
        self.assertEqual(isbn13_check_digit("978487311336"), 4)

    def test_check_digit_zero(self):
        # 合計が 10 の倍数になる場合は検査数字 0
        self.assertEqual(isbn13_check_digit("000000000000"), 0)

    def test_hyphen_is_removed(self):
        # ハイフンを取り除いてから計算する
        self.assertEqual(isbn13_check_digit("978-0-306-40615"), 7)

    def test_wrong_length_is_value_error(self):
        # 桁数が 12 でなければ ValueError
        with self.assertRaises(ValueError):
            isbn13_check_digit("97803064061")
        with self.assertRaises(ValueError):
            isbn13_check_digit("9780306406155")
        with self.assertRaises(ValueError):
            isbn13_check_digit("")

    def test_non_digit_is_value_error(self):
        # 数字以外（X や英字）は ValueError
        with self.assertRaises(ValueError):
            isbn13_check_digit("97803064061X")
        with self.assertRaises(ValueError):
            isbn13_check_digit("97803064061a")

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            isbn13_check_digit(978030640615)


class TestToIsbn13(unittest.TestCase):
    """to_isbn13（ISBN-10 から ISBN-13 への変換）を確かめるテスト。"""

    def test_known_conversions(self):
        # 0306406152 → 978 + 030640615 + 7
        self.assertEqual(to_isbn13("0306406152"), "9780306406157")
        # 4873113369 → 978 + 487311336 + 4
        self.assertEqual(to_isbn13("4873113369"), "9784873113364")
        # 080442957X → 978 + 080442957 + 3
        self.assertEqual(to_isbn13("080442957X"), "9780804429573")
        # 0000000000 → 978 + 000000000 + 2
        self.assertEqual(to_isbn13("0000000000"), "9780000000002")

    def test_hyphen_and_lowercase_x(self):
        # ハイフンを除き、x は X として扱う
        self.assertEqual(to_isbn13("4-87311-336-9"), "9784873113364")
        self.assertEqual(to_isbn13("080442957x"), "9780804429573")

    def test_invalid_isbn10_is_value_error(self):
        # 検査数字が違う ISBN-10 は ValueError
        with self.assertRaises(ValueError):
            to_isbn13("0306406153")
        # ISBN-13 を渡すと ValueError
        with self.assertRaises(ValueError):
            to_isbn13("9780306406157")
        # 桁数が足りなければ ValueError
        with self.assertRaises(ValueError):
            to_isbn13("030640615")

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            to_isbn13(306406152)


class TestToIsbn10(unittest.TestCase):
    """to_isbn10（978 で始まる ISBN-13 から ISBN-10 への変換）を確かめるテスト。"""

    def test_known_conversions(self):
        # 9780306406157 → 030640615 + 2
        self.assertEqual(to_isbn10("9780306406157"), "0306406152")
        # 9784873113364 → 487311336 + 9
        self.assertEqual(to_isbn10("9784873113364"), "4873113369")
        # 9780804429573 → 080442957 + X（検査数字が X の場合）
        self.assertEqual(to_isbn10("9780804429573"), "080442957X")

    def test_hyphen_is_removed(self):
        # ハイフンを取り除いてから変換する
        self.assertEqual(to_isbn10("978-0-8044-2957-3"), "080442957X")

    def test_979_is_value_error(self):
        # 979 で始まる正しい ISBN-13 は ValueError
        with self.assertRaises(ValueError):
            to_isbn10("9791090636071")

    def test_invalid_isbn13_is_value_error(self):
        # 検査数字が違う ISBN-13 は ValueError
        with self.assertRaises(ValueError):
            to_isbn10("9780306406158")
        # ISBN-10 を渡すと ValueError
        with self.assertRaises(ValueError):
            to_isbn10("0306406152")
        # 桁数が足りなければ ValueError
        with self.assertRaises(ValueError):
            to_isbn10("978030640615")

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            to_isbn10(9780306406157)


class TestRoundTrip(unittest.TestCase):
    """ISBN-10 と ISBN-13 の変換が往復で元に戻ることを確かめるテスト。"""

    def test_isbn10_to_isbn13_and_back(self):
        # ISBN-10 → ISBN-13 → ISBN-10 で元に戻る
        for isbn10 in VALID_ISBN10:
            with self.subTest(isbn10=isbn10):
                self.assertEqual(to_isbn10(to_isbn13(isbn10)), isbn10)

    def test_isbn13_to_isbn10_and_back(self):
        # 978 で始まる ISBN-13 → ISBN-10 → ISBN-13 で元に戻る
        for isbn13 in ("9780306406157", "9780804429573", "9784873113364", "9780000000002"):
            with self.subTest(isbn13=isbn13):
                self.assertEqual(to_isbn13(to_isbn10(isbn13)), isbn13)


class TestIsJapaneseIsbn(unittest.TestCase):
    """is_japanese_isbn（978-4 で始まる ISBN-13 の判定）を確かめるテスト。"""

    def test_japanese_isbn13_is_true(self):
        # 978-4 で始まる正しい ISBN-13
        self.assertTrue(is_japanese_isbn("9784873113364"))
        self.assertTrue(is_japanese_isbn("978-4-87311-336-4"))

    def test_other_prefix_is_false(self):
        # 978-0 は日本の出版物ではない
        self.assertFalse(is_japanese_isbn("9780306406157"))
        # 979 で始まるものも対象外
        self.assertFalse(is_japanese_isbn("9791090636071"))

    def test_isbn10_is_false(self):
        # ISBN-10 は対象外（変換せず False）
        self.assertFalse(is_japanese_isbn("4873113369"))

    def test_invalid_isbn13_is_false(self):
        # 検査数字が違う 978-4 は False（例外は投げない）
        self.assertFalse(is_japanese_isbn("9784873113365"))
        self.assertFalse(is_japanese_isbn(""))

    def test_type_error_for_non_str(self):
        # str 以外は TypeError
        with self.assertRaises(TypeError):
            is_japanese_isbn(9784873113364)


class TestJapaneseAliases(unittest.TestCase):
    """日本語別名（日本語.py）が英語名と同じ関数オブジェクトであることを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 日本語名は英語名と同じ関数
        self.assertIs(日本語.ISBN検査, is_valid_isbn)
        self.assertIs(日本語.ISBN13検査数字, isbn13_check_digit)
        self.assertIs(日本語.ISBN13化, to_isbn13)
        self.assertIs(日本語.ISBN10化, to_isbn10)
        self.assertIs(日本語.日本のISBN, is_japanese_isbn)


if __name__ == "__main__":
    unittest.main()
