"""jp_tax の単体テスト（unittest）。

期待値は、設計書の計算の規則（税率 10%・8%、端数処理の 3 種類）から手計算した値だけを書く。
"""

import unittest

from jp_tax import tax_amount, with_tax, without_tax
import 日本語

# 端数処理の全種類（テストの繰り返しに使う）
ROUNDINGS = ("floor", "round", "ceil")


class TestTaxAmount(unittest.TestCase):
    """消費税額（tax_amount）の計算を確かめるテスト。"""

    def test_rate_10_each_rounding(self):
        # 1 円 × 10% = 0.1 円 → 切り捨て 0・四捨五入 0・切り上げ 1
        self.assertEqual(tax_amount(1, 10, "floor"), 0)
        self.assertEqual(tax_amount(1, 10, "round"), 0)
        self.assertEqual(tax_amount(1, 10, "ceil"), 1)
        # 99 円 × 10% = 9.9 円 → 切り捨て 9・四捨五入 10・切り上げ 10
        self.assertEqual(tax_amount(99, 10, "floor"), 9)
        self.assertEqual(tax_amount(99, 10, "round"), 10)
        self.assertEqual(tax_amount(99, 10, "ceil"), 10)
        # 1000 円 × 10% = 100 円（割り切れる）→ どの端数処理でも 100
        self.assertEqual(tax_amount(1000, 10, "floor"), 100)
        self.assertEqual(tax_amount(1000, 10, "round"), 100)
        self.assertEqual(tax_amount(1000, 10, "ceil"), 100)

    def test_rate_8_each_rounding(self):
        # 1 円 × 8% = 0.08 円 → 切り捨て 0・四捨五入 0・切り上げ 1
        self.assertEqual(tax_amount(1, 8, "floor"), 0)
        self.assertEqual(tax_amount(1, 8, "round"), 0)
        self.assertEqual(tax_amount(1, 8, "ceil"), 1)
        # 99 円 × 8% = 7.92 円 → 切り捨て 7・四捨五入 8・切り上げ 8
        self.assertEqual(tax_amount(99, 8, "floor"), 7)
        self.assertEqual(tax_amount(99, 8, "round"), 8)
        self.assertEqual(tax_amount(99, 8, "ceil"), 8)
        # 1000 円 × 8% = 80 円（割り切れる）→ どの端数処理でも 80
        self.assertEqual(tax_amount(1000, 8, "floor"), 80)
        self.assertEqual(tax_amount(1000, 8, "round"), 80)
        self.assertEqual(tax_amount(1000, 8, "ceil"), 80)

    def test_defaults(self):
        # 省略時は税率 10%・切り捨て。99 円の 9.9 円は 9 円
        self.assertEqual(tax_amount(99), 9)


class TestWithTax(unittest.TestCase):
    """税込額（with_tax）の計算を確かめるテスト。"""

    def test_rate_10_each_rounding(self):
        # 1 + 0 = 1（切り捨て）、1 + 0 = 1（四捨五入）、1 + 1 = 2（切り上げ）
        self.assertEqual(with_tax(1, 10, "floor"), 1)
        self.assertEqual(with_tax(1, 10, "round"), 1)
        self.assertEqual(with_tax(1, 10, "ceil"), 2)
        # 99 + 9 = 108、99 + 10 = 109、99 + 10 = 109
        self.assertEqual(with_tax(99, 10, "floor"), 108)
        self.assertEqual(with_tax(99, 10, "round"), 109)
        self.assertEqual(with_tax(99, 10, "ceil"), 109)
        # 1000 + 100 = 1100（どの端数処理でも同じ）
        self.assertEqual(with_tax(1000, 10, "floor"), 1100)
        self.assertEqual(with_tax(1000, 10, "round"), 1100)
        self.assertEqual(with_tax(1000, 10, "ceil"), 1100)

    def test_rate_8_each_rounding(self):
        # 1 + 0 = 1（切り捨て）、1 + 0 = 1（四捨五入）、1 + 1 = 2（切り上げ）
        self.assertEqual(with_tax(1, 8, "floor"), 1)
        self.assertEqual(with_tax(1, 8, "round"), 1)
        self.assertEqual(with_tax(1, 8, "ceil"), 2)
        # 99 + 7 = 106、99 + 8 = 107、99 + 8 = 107
        self.assertEqual(with_tax(99, 8, "floor"), 106)
        self.assertEqual(with_tax(99, 8, "round"), 107)
        self.assertEqual(with_tax(99, 8, "ceil"), 107)
        # 1000 + 80 = 1080（どの端数処理でも同じ）
        self.assertEqual(with_tax(1000, 8, "floor"), 1080)
        self.assertEqual(with_tax(1000, 8, "round"), 1080)
        self.assertEqual(with_tax(1000, 8, "ceil"), 1080)

    def test_defaults(self):
        # 省略時は税率 10%・切り捨て。1000 + 100 = 1100
        self.assertEqual(with_tax(1000), 1100)


class TestWithoutTax(unittest.TestCase):
    """税抜額（without_tax）の計算を確かめるテスト。税込 ÷ (1 + 税率/100) を端数処理する。"""

    def test_rate_10_each_rounding(self):
        # 1 ÷ 1.1 = 0.909… → 切り捨て 0・四捨五入 1・切り上げ 1
        self.assertEqual(without_tax(1, 10, "floor"), 0)
        self.assertEqual(without_tax(1, 10, "round"), 1)
        self.assertEqual(without_tax(1, 10, "ceil"), 1)
        # 99 ÷ 1.1 = 90（割り切れる）→ どの端数処理でも 90
        self.assertEqual(without_tax(99, 10, "floor"), 90)
        self.assertEqual(without_tax(99, 10, "round"), 90)
        self.assertEqual(without_tax(99, 10, "ceil"), 90)
        # 1000 ÷ 1.1 = 909.0909… → 切り捨て 909・四捨五入 909・切り上げ 910
        self.assertEqual(without_tax(1000, 10, "floor"), 909)
        self.assertEqual(without_tax(1000, 10, "round"), 909)
        self.assertEqual(without_tax(1000, 10, "ceil"), 910)

    def test_rate_8_each_rounding(self):
        # 1 ÷ 1.08 = 0.925… → 切り捨て 0・四捨五入 1・切り上げ 1
        self.assertEqual(without_tax(1, 8, "floor"), 0)
        self.assertEqual(without_tax(1, 8, "round"), 1)
        self.assertEqual(without_tax(1, 8, "ceil"), 1)
        # 99 ÷ 1.08 = 91.666… → 切り捨て 91・四捨五入 92・切り上げ 92
        self.assertEqual(without_tax(99, 8, "floor"), 91)
        self.assertEqual(without_tax(99, 8, "round"), 92)
        self.assertEqual(without_tax(99, 8, "ceil"), 92)
        # 1000 ÷ 1.08 = 925.925… → 切り捨て 925・四捨五入 926・切り上げ 926
        self.assertEqual(without_tax(1000, 8, "floor"), 925)
        self.assertEqual(without_tax(1000, 8, "round"), 926)
        self.assertEqual(without_tax(1000, 8, "ceil"), 926)

    def test_defaults(self):
        # 省略時は税率 10%・切り捨て。1000 ÷ 1.1 = 909.09… → 909
        self.assertEqual(without_tax(1000), 909)


class TestRoundTrip(unittest.TestCase):
    """税込→税抜→税込の往復の差が 1 円以内であることを確かめるテスト。"""

    def test_round_trip_within_one_yen(self):
        # 税込額の例（1 円・99 円・1000 円などを含む）
        samples = (1, 99, 100, 1000, 1080, 1100, 12345)
        for rate in (10, 8):
            for rounding in ROUNDINGS:
                for price_with_tax in samples:
                    # 税込 → 税抜 → 税込
                    price = without_tax(price_with_tax, rate, rounding)
                    back = with_tax(price, rate, rounding)
                    with self.subTest(rate=rate, rounding=rounding, price_with_tax=price_with_tax):
                        self.assertLessEqual(abs(back - price_with_tax), 1)


class TestZeroAndRateZero(unittest.TestCase):
    """0 円と税率 0% の場合を確かめるテスト。"""

    def test_zero_yen(self):
        # 0 円は、どの税率・端数処理でも 0 円のまま
        for rounding in ROUNDINGS:
            with self.subTest(rounding=rounding):
                self.assertEqual(tax_amount(0, 10, rounding), 0)
                self.assertEqual(with_tax(0, 10, rounding), 0)
                self.assertEqual(without_tax(0, 10, rounding), 0)

    def test_rate_zero(self):
        # 税率 0% は消費税 0 円。税込額と税抜額は元の金額と同じ
        for rounding in ROUNDINGS:
            with self.subTest(rounding=rounding):
                self.assertEqual(tax_amount(1000, 0, rounding), 0)
                self.assertEqual(with_tax(1000, 0, rounding), 1000)
                self.assertEqual(without_tax(1000, 0, rounding), 1000)


class TestInvalidInput(unittest.TestCase):
    """不正な入力で例外になることを確かめるテスト。"""

    FUNCTIONS = (tax_amount, with_tax, without_tax)

    def test_negative_price_is_value_error(self):
        # 金額が負なら ValueError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__):
                with self.assertRaises(ValueError):
                    func(-1)

    def test_bool_price_is_type_error(self):
        # bool は金額として受け付けないため TypeError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__):
                with self.assertRaises(TypeError):
                    func(True)

    def test_float_price_is_type_error(self):
        # 小数の金額は TypeError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__):
                with self.assertRaises(TypeError):
                    func(1.5)

    def test_rate_out_of_range_is_value_error(self):
        # 税率が 0 から 100 の範囲外なら ValueError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__, rate=-1):
                with self.assertRaises(ValueError):
                    func(1000, -1)
            with self.subTest(func=func.__name__, rate=101):
                with self.assertRaises(ValueError):
                    func(1000, 101)

    def test_rate_bool_or_float_is_type_error(self):
        # bool や小数の税率は TypeError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__, rate="True"):
                with self.assertRaises(TypeError):
                    func(1000, True)
            with self.subTest(func=func.__name__, rate="8.0"):
                with self.assertRaises(TypeError):
                    func(1000, 8.0)

    def test_unknown_rounding_is_value_error(self):
        # 不明な端数処理の名前は ValueError
        for func in self.FUNCTIONS:
            with self.subTest(func=func.__name__):
                with self.assertRaises(ValueError):
                    func(1000, 10, "down")

    def test_rounding_name_is_case_sensitive(self):
        # 大文字の名前は対応表にないため ValueError
        with self.assertRaises(ValueError):
            tax_amount(1000, 10, "FLOOR")


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.税込額, with_tax)
        self.assertIs(日本語.税抜額, without_tax)
        self.assertIs(日本語.消費税額, tax_amount)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ（税込 1000 円 → 税抜 909 円）
        self.assertEqual(日本語.税抜額(1000), 909)
        self.assertEqual(日本語.税込額(1000), 1100)
        self.assertEqual(日本語.消費税額(1000), 100)


if __name__ == "__main__":
    unittest.main()
