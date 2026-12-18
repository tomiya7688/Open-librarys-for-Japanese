"""jp_age の unittest。満年齢・数え年・年齢区分の規則と、誕生日の前後・閏年・例外を確かめる。"""

import datetime
import unittest

import jp_age as ja
import 日本語 as alias


# {
#   "責務": {"FullAgeTests": "満年齢の計算規則（誕生日の前後・2 月 29 日生まれ）を確かめる"},
#   "処理": ["誕生日の前日・当日・翌日の境目を確かめる", "2 月 29 日生まれの平年と閏年の扱いを確かめる"],
#   "フィールド": {}
# }
class FullAgeTests(unittest.TestCase):
    # 満年齢の境目と閏年の規則をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_birthday_boundary": "誕生日の前日・当日・翌日で満年齢が 1 変わることを確かめる"},
    #   "処理": ["前日は年齢が上がらないことを確かめる", "当日は 1 歳加わることを確かめる", "翌日も同じ年齢のままであることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_birthday_boundary(self):
        # 誕生日は 2000 年 6 月 15 日とする
        birth = datetime.date(2000, 6, 15)
        # 前日はまだ 19 歳
        self.assertEqual(ja.full_age(birth, datetime.date(2020, 6, 14)), 19)
        # 当日から 20 歳
        self.assertEqual(ja.full_age(birth, datetime.date(2020, 6, 15)), 20)
        # 翌日も 20 歳のまま
        self.assertEqual(ja.full_age(birth, datetime.date(2020, 6, 16)), 20)

    # {
    #   "責務": {"test_same_day_is_zero": "生まれた日当日の満年齢が 0 になることを確かめる"},
    #   "処理": ["生年月日と基準日を同じ日にする", "満年齢が 0 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_day_is_zero(self):
        # 生まれた日は 0 歳
        day = datetime.date(2024, 4, 1)
        self.assertEqual(ja.full_age(day, day), 0)

    # {
    #   "責務": {"test_leap_birth_in_common_year": "2 月 29 日生まれが平年では 3 月 1 日に誕生日を迎えることを確かめる"},
    #   "処理": ["2 月 28 日は誕生日前として扱うことを確かめる", "3 月 1 日に 1 歳加わることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_leap_birth_in_common_year(self):
        # 2000 年 2 月 29 日生まれ（閏年）
        birth = datetime.date(2000, 2, 29)
        # 2023 年は平年。2 月 28 日はまだ誕生日前なので 22 歳
        self.assertEqual(ja.full_age(birth, datetime.date(2023, 2, 28)), 22)
        # 平年の 3 月 1 日に誕生日とみなし、23 歳になる
        self.assertEqual(ja.full_age(birth, datetime.date(2023, 3, 1)), 23)

    # {
    #   "責務": {"test_leap_birth_in_leap_year": "2 月 29 日生まれが閏年では 2 月 29 日に誕生日を迎えることを確かめる"},
    #   "処理": ["閏年の 2 月 28 日は誕生日前として扱うことを確かめる", "閏年の 2 月 29 日に 1 歳加わることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_leap_birth_in_leap_year(self):
        # 2000 年 2 月 29 日生まれ
        birth = datetime.date(2000, 2, 29)
        # 2024 年は閏年。2 月 28 日はまだ 23 歳
        self.assertEqual(ja.full_age(birth, datetime.date(2024, 2, 28)), 23)
        # 閏年の 2 月 29 日に 24 歳になる
        self.assertEqual(ja.full_age(birth, datetime.date(2024, 2, 29)), 24)
        # 翌年（平年）の 2 月 28 日は、3 月 1 日の誕生日前なので 24 歳のまま
        self.assertEqual(ja.full_age(birth, datetime.date(2025, 2, 28)), 24)
        # 2025 年の 3 月 1 日に 25 歳になる
        self.assertEqual(ja.full_age(birth, datetime.date(2025, 3, 1)), 25)

    # {
    #   "責務": {"test_leap_birth_century_rule": "100 年の倍数の平年（2100 年）でも 3 月 1 日を誕生日とみなすことを確かめる"},
    #   "処理": ["2100 年 2 月 28 日は誕生日前として扱うことを確かめる", "2100 年 3 月 1 日に 1 歳加わることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_leap_birth_century_rule(self):
        # 2000 年 2 月 29 日生まれ。2100 年は 100 で割り切れるが 400 では割り切れない平年
        birth = datetime.date(2000, 2, 29)
        self.assertEqual(ja.full_age(birth, datetime.date(2100, 2, 28)), 99)
        self.assertEqual(ja.full_age(birth, datetime.date(2100, 3, 1)), 100)


# {
#   "責務": {"KazoeAgeTests": "数え年の計算規則と、満年齢との関係を確かめる"},
#   "処理": ["誕生日の前後に関係なく生まれた年を 1 歳とすることを確かめる", "満年齢との差を確かめる"],
#   "フィールド": {}
# }
class KazoeAgeTests(unittest.TestCase):
    # 数え年の計算と満年齢との違いを確かめるテストクラス

    # {
    #   "責務": {"test_kazoe_ignores_birthday": "誕生日の前後で数え年が変わらないことを確かめる"},
    #   "処理": ["誕生日の前日・当日・翌日の数え年を求める", "いずれも基準年の年の差に 1 を足した値になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kazoe_ignores_birthday(self):
        # 誕生日は 2000 年 6 月 15 日
        birth = datetime.date(2000, 6, 15)
        # 前日・当日・翌日とも、2020 - 2000 + 1 = 21
        self.assertEqual(ja.kazoe_age(birth, datetime.date(2020, 6, 14)), 21)
        self.assertEqual(ja.kazoe_age(birth, datetime.date(2020, 6, 15)), 21)
        self.assertEqual(ja.kazoe_age(birth, datetime.date(2020, 6, 16)), 21)

    # {
    #   "責務": {"test_kazoe_same_day_is_one": "生まれた日当日の数え年が 1 になることを確かめる"},
    #   "処理": ["生年月日と基準日を同じ日にする", "数え年が 1 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kazoe_same_day_is_one(self):
        # 生まれた日は数え年 1 歳
        day = datetime.date(2024, 4, 1)
        self.assertEqual(ja.kazoe_age(day, day), 1)

    # {
    #   "責務": {"test_kazoe_minus_full_age": "数え年と満年齢の差が、誕生日を過ぎたら 1、まだなら 2 になることを確かめる"},
    #   "処理": ["誕生日を過ぎた日の差が 1 であることを確かめる", "誕生日より前の日の差が 2 であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_kazoe_minus_full_age(self):
        # 数え年は誕生日に関係なく年の差に 1 を足すため、満年齢との差は誕生日の前後で変わる
        birth = datetime.date(2000, 6, 15)
        # 誕生日を過ぎた後：数え年 21、満年齢 20（差 1）
        after = datetime.date(2020, 6, 15)
        self.assertEqual(ja.kazoe_age(birth, after) - ja.full_age(birth, after), 1)
        # 誕生日より前：数え年 21、満年齢 19（差 2）
        before = datetime.date(2020, 6, 14)
        self.assertEqual(ja.kazoe_age(birth, before) - ja.full_age(birth, before), 2)


# {
#   "責務": {"AgeGroupTests": "年齢区分の境目と、年齢の型・範囲の検査を確かめる"},
#   "処理": ["未成年・成人・高齢者の境目を確かめる", "不正な型と負の値の例外を確かめる"],
#   "フィールド": {}
# }
class AgeGroupTests(unittest.TestCase):
    # 年齢区分の境目と例外をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_group_boundaries": "18 歳と 65 歳の境目で区分が変わることを確かめる"},
    #   "処理": ["17 歳は未成年、18 歳は成人とすることを確かめる", "64 歳は成人、65 歳は高齢者とすることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_group_boundaries(self):
        # 18 歳未満は未成年、18 歳以上は成人
        self.assertEqual(ja.age_group(0), "未成年")
        self.assertEqual(ja.age_group(17), "未成年")
        self.assertEqual(ja.age_group(18), "成人")
        # 65 歳未満は成人、65 歳以上は高齢者
        self.assertEqual(ja.age_group(64), "成人")
        self.assertEqual(ja.age_group(65), "高齢者")
        self.assertEqual(ja.age_group(100), "高齢者")

    # {
    #   "責務": {"test_group_rejects_bool_and_float": "bool と小数と文字列を TypeError にすることを確かめる"},
    #   "処理": ["True と False を渡して TypeError を確かめる", "小数と文字列を渡して TypeError を確かめる", "None を渡して TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_group_rejects_bool_and_float(self):
        # bool は int の下位型だが、年齢としては受け付けない
        for value in (True, False, 1.0, 20.5, "20", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    ja.age_group(value)

    # {
    #   "責務": {"test_group_rejects_negative": "負の年齢を ValueError にすることを確かめる"},
    #   "処理": ["-1 を渡して ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_group_rejects_negative(self):
        # 年齢は 0 以上の整数のみ
        with self.assertRaises(ValueError):
            ja.age_group(-1)


# {
#   "責務": {"InputErrorTests": "生年月日と基準日の型・順序の例外を確かめる"},
#   "処理": ["文字列・datetime.datetime・bool などを TypeError にすることを確かめる", "基準日が生年月日より前なら ValueError にすることを確かめる"],
#   "フィールド": {}
# }
class InputErrorTests(unittest.TestCase):
    # 入力の型と順序の検査をまとめて確かめるテストクラス

    # {
    #   "責務": {"test_string_input_raises_type_error": "文字列の日付を TypeError にすることを確かめる"},
    #   "処理": ["満年齢と数え年の両方に文字列を渡す", "TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_string_input_raises_type_error(self):
        # 文字列は日付として受け付けない
        with self.assertRaises(TypeError):
            ja.full_age("2000-06-15", datetime.date(2020, 6, 15))
        with self.assertRaises(TypeError):
            ja.full_age(datetime.date(2000, 6, 15), "2020-06-15")
        with self.assertRaises(TypeError):
            ja.kazoe_age("2000-06-15", datetime.date(2020, 6, 15))
        with self.assertRaises(TypeError):
            ja.kazoe_age(datetime.date(2000, 6, 15), "2020-06-15")

    # {
    #   "責務": {"test_datetime_input_raises_type_error": "datetime.datetime を TypeError にすることを確かめる"},
    #   "処理": ["生年月日に datetime.datetime を渡す", "基準日に datetime.datetime を渡す", "両関数で TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_datetime_input_raises_type_error(self):
        # datetime.datetime は date の下位型だが、ここでは受け付けない
        dt = datetime.datetime(2000, 6, 15, 0, 0)
        day = datetime.date(2020, 6, 15)
        with self.assertRaises(TypeError):
            ja.full_age(dt, day)
        with self.assertRaises(TypeError):
            ja.full_age(datetime.date(2000, 6, 15), datetime.datetime(2020, 6, 15, 0, 0))
        with self.assertRaises(TypeError):
            ja.kazoe_age(dt, day)
        with self.assertRaises(TypeError):
            ja.kazoe_age(datetime.date(2000, 6, 15), datetime.datetime(2020, 6, 15, 0, 0))

    # {
    #   "責務": {"test_other_types_raise_type_error": "None・整数・bool を TypeError にすることを確かめる"},
    #   "処理": ["None・整数・bool を生年月日と基準日に渡す", "いずれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_other_types_raise_type_error(self):
        # 日付以外の値はすべて弾く
        day = datetime.date(2020, 6, 15)
        for value in (None, 2000, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    ja.full_age(value, day)
                with self.assertRaises(TypeError):
                    ja.full_age(day, value)
                with self.assertRaises(TypeError):
                    ja.kazoe_age(value, day)

    # {
    #   "責務": {"test_today_before_birth_raises_value_error": "基準日が生年月日より前なら ValueError にすることを確かめる"},
    #   "処理": ["基準日を生年月日の前日にする", "満年齢と数え年の両方で ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_today_before_birth_raises_value_error(self):
        # 生年月日は 2000 年 6 月 15 日、基準日はその前日
        birth = datetime.date(2000, 6, 15)
        before = datetime.date(2000, 6, 14)
        with self.assertRaises(ValueError):
            ja.full_age(birth, before)
        with self.assertRaises(ValueError):
            ja.kazoe_age(birth, before)


# {
#   "責務": {"JapaneseAliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["満年齢・数え年・年齢区分の別名が同じ関数オブジェクトであることを確かめる", "別名経由の計算結果が一致することを確かめる"],
#   "フィールド": {}
# }
class JapaneseAliasTests(unittest.TestCase):
    # 日本語.py の別名を確かめるテストクラス

    # {
    #   "責務": {"test_aliases_are_same_functions": "別名が英語名と同じ関数オブジェクトを指すことを確かめる"},
    #   "処理": ["満年齢・数え年・年齢区分を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_functions(self):
        # 別名は同じ関数オブジェクトであるべき
        self.assertIs(alias.満年齢, ja.full_age)
        self.assertIs(alias.数え年, ja.kazoe_age)
        self.assertIs(alias.年齢区分, ja.age_group)

    # {
    #   "責務": {"test_alias_results": "別名経由の計算結果が英語名と一致することを確かめる"},
    #   "処理": ["別名で満年齢・数え年・年齢区分を求める", "英語名の結果と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_results(self):
        # 別名で呼んでも同じ結果になる
        birth = datetime.date(2000, 6, 15)
        day = datetime.date(2020, 6, 15)
        self.assertEqual(alias.満年齢(birth, day), 20)
        self.assertEqual(alias.数え年(birth, day), 21)
        self.assertEqual(alias.年齢区分(20), "成人")


if __name__ == "__main__":
    unittest.main()
