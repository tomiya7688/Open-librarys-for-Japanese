"""jp_bank_code の単体テスト（unittest）。

期待値は、設計書の規則（金融機関コードは数字 4 桁、支店コードは数字 3 桁、全角と前後の空白は半角に直す）
から手計算した値だけを書く。
"""

import unittest

from jp_bank_code import (
    is_valid_bank_code,
    is_valid_branch_code,
    normalize_bank_code,
    normalize_branch_code,
)
import 日本語


class TestNormalizeBankCode(unittest.TestCase):
    """金融機関コードの整形（normalize_bank_code）を確かめるテスト。"""

    def test_four_digits_are_kept(self):
        # 数字 4 桁はそのまま返る
        self.assertEqual(normalize_bank_code("0001"), "0001")
        self.assertEqual(normalize_bank_code("9999"), "9999")

    def test_fullwidth_digits_become_halfwidth(self):
        # 全角の ０００１ は半角の 0001 になる
        self.assertEqual(normalize_bank_code("０００１"), "0001")
        self.assertEqual(normalize_bank_code("０１２３"), "0123")

    def test_surrounding_spaces_are_removed(self):
        # 前後の半角の空白は取り除かれる
        self.assertEqual(normalize_bank_code(" 0001 "), "0001")
        # 前後の全角の空白（U+3000）も取り除かれる
        self.assertEqual(normalize_bank_code("\u3000０００１\u3000"), "0001")

    def test_three_digits_raise_value_error(self):
        # 3 桁は 0 埋めされず ValueError になる（001 は支店コードとしては正しい）
        with self.assertRaises(ValueError):
            normalize_bank_code("001")

    def test_five_digits_raise_value_error(self):
        # 5 桁は ValueError になる
        with self.assertRaises(ValueError):
            normalize_bank_code("12345")

    def test_letters_raise_value_error(self):
        # 英字を含むと ValueError になる
        with self.assertRaises(ValueError):
            normalize_bank_code("00A1")

    def test_inner_space_raises_value_error(self):
        # 途中の空白は受け付けない
        with self.assertRaises(ValueError):
            normalize_bank_code("00 1")

    def test_hyphen_raises_value_error(self):
        # ハイフンは受け付けない
        with self.assertRaises(ValueError):
            normalize_bank_code("0-01")

    def test_empty_and_blank_raise_value_error(self):
        # 空文字列と空白だけの文字列は ValueError になる
        with self.assertRaises(ValueError):
            normalize_bank_code("")
        with self.assertRaises(ValueError):
            normalize_bank_code("   ")

    def test_non_ascii_digits_raise_value_error(self):
        # アラビア・インドの数字（٠〜٩）は '0'〜'9' ではないので ValueError になる
        with self.assertRaises(ValueError):
            normalize_bank_code("٠٠٠١")


class TestNormalizeBranchCode(unittest.TestCase):
    """支店コードの整形（normalize_branch_code）を確かめるテスト。"""

    def test_three_digits_are_kept(self):
        # 数字 3 桁はそのまま返る（001 は 0 埋めされず 001 のまま）
        self.assertEqual(normalize_branch_code("001"), "001")
        self.assertEqual(normalize_branch_code("123"), "123")

    def test_fullwidth_digits_become_halfwidth(self):
        # 全角の ０１２ は半角の 012 になる
        self.assertEqual(normalize_branch_code("０１２"), "012")

    def test_surrounding_spaces_are_removed(self):
        # 前後の空白は取り除かれる
        self.assertEqual(normalize_branch_code(" 123 "), "123")
        self.assertEqual(normalize_branch_code("\u3000００１\u3000"), "001")

    def test_two_digits_raise_value_error(self):
        # 2 桁は 0 埋めされず ValueError になる
        with self.assertRaises(ValueError):
            normalize_branch_code("12")

    def test_four_digits_raise_value_error(self):
        # 4 桁は ValueError になる
        with self.assertRaises(ValueError):
            normalize_branch_code("1234")

    def test_letters_raise_value_error(self):
        # 英字を含むと ValueError になる
        with self.assertRaises(ValueError):
            normalize_branch_code("1A2")

    def test_inner_space_raises_value_error(self):
        # 途中の空白は受け付けない
        with self.assertRaises(ValueError):
            normalize_branch_code("1 2")

    def test_hyphen_raises_value_error(self):
        # ハイフンは受け付けない
        with self.assertRaises(ValueError):
            normalize_branch_code("1-2")


class TestIsValidBankCode(unittest.TestCase):
    """金融機関コードの検査（is_valid_bank_code）を確かめるテスト。"""

    def test_valid_codes_are_true(self):
        # 数字 4 桁、全角、前後の空白つきは True
        self.assertIs(is_valid_bank_code("0001"), True)
        self.assertIs(is_valid_bank_code("０００１"), True)
        self.assertIs(is_valid_bank_code(" 0001 "), True)

    def test_invalid_codes_are_false(self):
        # 3 桁・5 桁・英字・途中の空白・ハイフン・空文字列は False（例外は投げない）
        self.assertIs(is_valid_bank_code("001"), False)
        self.assertIs(is_valid_bank_code("12345"), False)
        self.assertIs(is_valid_bank_code("00A1"), False)
        self.assertIs(is_valid_bank_code("00 1"), False)
        self.assertIs(is_valid_bank_code("0-01"), False)
        self.assertIs(is_valid_bank_code(""), False)


class TestIsValidBranchCode(unittest.TestCase):
    """支店コードの検査（is_valid_branch_code）を確かめるテスト。"""

    def test_valid_codes_are_true(self):
        # 数字 3 桁、全角、前後の空白つきは True
        self.assertIs(is_valid_branch_code("001"), True)
        self.assertIs(is_valid_branch_code("０１２"), True)
        self.assertIs(is_valid_branch_code(" 123 "), True)

    def test_invalid_codes_are_false(self):
        # 2 桁・4 桁・英字・途中の空白・ハイフンは False（例外は投げない）
        self.assertIs(is_valid_branch_code("12"), False)
        self.assertIs(is_valid_branch_code("1234"), False)
        self.assertIs(is_valid_branch_code("1A2"), False)
        self.assertIs(is_valid_branch_code("1 2"), False)
        self.assertIs(is_valid_branch_code("1-2"), False)


class TestTypeErrors(unittest.TestCase):
    """str 以外の入力が TypeError になることを確かめるテスト。"""

    def test_normalize_bank_code_rejects_non_str(self):
        # 整数・None・bytes は TypeError になる
        with self.assertRaises(TypeError):
            normalize_bank_code(1234)
        with self.assertRaises(TypeError):
            normalize_bank_code(None)
        with self.assertRaises(TypeError):
            normalize_bank_code(b"0001")

    def test_normalize_branch_code_rejects_non_str(self):
        # 整数・None は TypeError になる
        with self.assertRaises(TypeError):
            normalize_branch_code(123)
        with self.assertRaises(TypeError):
            normalize_branch_code(None)

    def test_is_valid_codes_reject_non_str(self):
        # 型違いは False ではなく TypeError になる（形式の不正とは区別する）
        with self.assertRaises(TypeError):
            is_valid_bank_code(1234)
        with self.assertRaises(TypeError):
            is_valid_branch_code(None)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_objects(self):
        # 別名は英語名と同じ関数オブジェクトである
        self.assertIs(日本語.金融機関コード整形, normalize_bank_code)
        self.assertIs(日本語.支店コード整形, normalize_branch_code)
        self.assertIs(日本語.金融機関コード検査, is_valid_bank_code)
        self.assertIs(日本語.支店コード検査, is_valid_branch_code)

    def test_aliases_work(self):
        # 別名で呼んでも同じ結果になる
        self.assertEqual(日本語.金融機関コード整形("０００１"), "0001")
        self.assertEqual(日本語.支店コード整形("001"), "001")
        self.assertIs(日本語.金融機関コード検査("001"), False)
        self.assertIs(日本語.支店コード検査("０１２"), True)


if __name__ == "__main__":
    unittest.main()
