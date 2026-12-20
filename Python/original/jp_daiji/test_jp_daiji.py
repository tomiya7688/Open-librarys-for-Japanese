"""jp_daiji の単体テスト（unittest）。

期待値は、設計書の規則（大字・阡佰拾・萬億・0 の桁は書かない・1 は壱）から手計算した値だけを書く。
"""

import unittest

from jp_daiji import to_daiji_amount
import 日本語


class TestToDaijiAmount(unittest.TestCase):
    """大字金額（to_daiji_amount）の変換を確かめるテスト。"""

    def test_small_values(self):
        # 0 は「零」、1 は「壱」
        self.assertEqual(to_daiji_amount(0), "零")
        self.assertEqual(to_daiji_amount(1), "壱")
        # 10 は「壱拾」（1 は必ず壱と書く）
        self.assertEqual(to_daiji_amount(10), "壱拾")
        # 100 は「壱佰」、1000 は「壱阡」
        self.assertEqual(to_daiji_amount(100), "壱佰")
        self.assertEqual(to_daiji_amount(1000), "壱阡")

    def test_digits_within_section(self):
        # 1234 は「壱阡弐佰参拾肆」（各桁の大字と単位）
        self.assertEqual(to_daiji_amount(1234), "壱阡弐佰参拾肆")
        # 0 の桁は書かない（1001 は「壱阡壱」）
        self.assertEqual(to_daiji_amount(1001), "壱阡壱")

    def test_man_unit(self):
        # 10000 は「壱萬」（区切りの値が 0 の単位は書かない）
        self.assertEqual(to_daiji_amount(10000), "壱萬")
        # 10001 は「壱萬壱」（下の区切りの 1 は壱）
        self.assertEqual(to_daiji_amount(10001), "壱萬壱")

    def test_oku_unit(self):
        # 10^8 は「壱億」（萬の区切りも 0 なので書かない）
        self.assertEqual(to_daiji_amount(10 ** 8), "壱億")
        # 2 億は「弐億」
        self.assertEqual(to_daiji_amount(2 * 10 ** 8), "弐億")

    def test_mixed_amount(self):
        # 12345678 は「壱阡弐佰参拾肆萬伍阡陸佰漆拾捌」
        self.assertEqual(to_daiji_amount(12345678), "壱阡弐佰参拾肆萬伍阡陸佰漆拾捌")

    def test_upper_limit_digits(self):
        # 10^12 未満の最大値 999999999999 は各区切りがすべて 9999
        self.assertEqual(
            to_daiji_amount(999999999999),
            "玖阡玖佰玖拾玖億玖阡玖佰玖拾玖萬玖阡玖佰玖拾玖",
        )

    def test_upper_limit_is_error(self):
        # 10^12 は範囲外なので ValueError
        with self.assertRaises(ValueError):
            to_daiji_amount(10 ** 12)

    def test_negative_is_error(self):
        # 負数は ValueError
        with self.assertRaises(ValueError):
            to_daiji_amount(-1)

    def test_bool_is_type_error(self):
        # bool は int の一種だが TypeError
        with self.assertRaises(TypeError):
            to_daiji_amount(True)
        with self.assertRaises(TypeError):
            to_daiji_amount(False)

    def test_float_is_type_error(self):
        # float は TypeError（1.0 でも受け付けない）
        with self.assertRaises(TypeError):
            to_daiji_amount(1.0)

    def test_other_types_are_type_error(self):
        # 文字列と None も TypeError
        with self.assertRaises(TypeError):
            to_daiji_amount("1")
        with self.assertRaises(TypeError):
            to_daiji_amount(None)


class TestJapaneseAlias(unittest.TestCase):
    """日本語別名（大字金額）の確認。"""

    def test_alias_is_same_function(self):
        # 大字金額は to_daiji_amount と同じ関数オブジェクト
        self.assertIs(日本語.大字金額, to_daiji_amount)
        self.assertEqual(日本語.大字金額(1234), "壱阡弐佰参拾肆")


if __name__ == "__main__":
    unittest.main()
