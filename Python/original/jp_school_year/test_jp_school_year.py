"""jp_school_year の単体テスト（unittest）。

期待値は、設計書の規則（学年は 4 月 2 日始まり、学齢は基準日の年度の終わりの 4 月 1 日時点の満年齢）から手計算した値だけを書く。
各テストの下に、計算の根拠を日付で書く。
"""

import datetime
import unittest

from jp_school_year import school_age, school_grade, school_stage
import 日本語


class TestSchoolGrade(unittest.TestCase):
    """学年（school_grade）の計算を確かめるテスト。"""

    def test_birth_4_1_and_4_2_are_in_different_grades(self):
        # 2001-04-01 生まれは 2006 年度（2006-04-02〜2007-04-01）の 1 年生。基準日 2007-03-31 は 2006 年度 → 1
        self.assertEqual(school_grade(datetime.date(2001, 4, 1), datetime.date(2007, 3, 31)), 1)
        # 2001-04-02 生まれは 2007 年度の 1 年生。基準日 2007-03-31 は 2006 年度 → 2006 - 2007 + 1 = 0
        self.assertEqual(school_grade(datetime.date(2001, 4, 2), datetime.date(2007, 3, 31)), 0)
        # 2001-04-02 生まれ、基準日 2007-04-02 は 2007 年度 → 2007 - 2007 + 1 = 1
        self.assertEqual(school_grade(datetime.date(2001, 4, 2), datetime.date(2007, 4, 2)), 1)
        # 2001-04-01 生まれ、基準日 2007-04-02 は 2007 年度 → 2007 - 2006 + 1 = 2
        self.assertEqual(school_grade(datetime.date(2001, 4, 1), datetime.date(2007, 4, 2)), 2)

    def test_base_date_4_1_and_4_2_boundary_increases_grade(self):
        # 2001-04-01 生まれ: 基準日 4/1 は 2006 年度 → 1、基準日 4/2 は 2007 年度 → 2（4/2 で 1 つ増える）
        self.assertEqual(school_grade(datetime.date(2001, 4, 1), datetime.date(2007, 4, 1)), 1)
        self.assertEqual(school_grade(datetime.date(2001, 4, 1), datetime.date(2007, 4, 2)), 2)
        # 2001-04-02 生まれ: 基準日 4/1 は 2006 年度 → 0（年長）、基準日 4/2 は 2007 年度 → 1（4/2 で 1 つ増える）
        self.assertEqual(school_grade(datetime.date(2001, 4, 2), datetime.date(2007, 4, 1)), 0)
        self.assertEqual(school_grade(datetime.date(2001, 4, 2), datetime.date(2007, 4, 2)), 1)

    def test_leap_day_birth_is_treated_as_february(self):
        # 2004-02-29 生まれは 2 月の生まれとして、2009 年度の 1 年生。基準日 2010-04-01 は 2009 年度 → 1
        self.assertEqual(school_grade(datetime.date(2004, 2, 29), datetime.date(2010, 4, 1)), 1)
        # 基準日 2010-04-02 は 2010 年度 → 2
        self.assertEqual(school_grade(datetime.date(2004, 2, 29), datetime.date(2010, 4, 2)), 2)

    def test_datetime_uses_date_part_only(self):
        # datetime の時刻は無視する。2001-04-02 23:30 生まれ、基準日 2007-04-02 00:01 → 1
        self.assertEqual(
            school_grade(datetime.datetime(2001, 4, 2, 23, 30), datetime.datetime(2007, 4, 2, 0, 1)),
            1,
        )
        # date と datetime の混在も使える。2001-04-01 生まれ、基準日 2007-04-02 → 2
        self.assertEqual(school_grade(datetime.datetime(2001, 4, 1, 0, 0), datetime.date(2007, 4, 2)), 2)

    def test_on_before_birth_raises_value_error(self):
        # 基準日 2007-04-01 が生年月日 2007-04-02 より前なので ValueError
        with self.assertRaises(ValueError):
            school_grade(datetime.date(2007, 4, 2), datetime.date(2007, 4, 1))

    def test_string_input_raises_type_error(self):
        # 生年月日が文字列なら TypeError
        with self.assertRaises(TypeError):
            school_grade("2001-04-01", datetime.date(2007, 4, 2))
        # 基準日が文字列なら TypeError
        with self.assertRaises(TypeError):
            school_grade(datetime.date(2001, 4, 1), "2007-04-02")


class TestSchoolAge(unittest.TestCase):
    """学齢（school_age）の計算を確かめるテスト。基準は基準日の年度の終わりの 4 月 1 日。"""

    def test_birth_4_1_and_4_2_age_differs(self):
        # 2001-04-01 生まれ、基準日 2006-04-02 は 2006 年度 → 基準 2007-04-01。2007 - 2001 = 6、誕生日 4/1 は基準日を過ぎない → 6
        self.assertEqual(school_age(datetime.date(2001, 4, 1), datetime.date(2006, 4, 2)), 6)
        # 2001-04-02 生まれ、基準日 2007-04-01 は 2006 年度 → 基準 2007-04-01。2007 - 2001 = 6、誕生日 4/2 は後 → 5
        self.assertEqual(school_age(datetime.date(2001, 4, 2), datetime.date(2007, 4, 1)), 5)
        # 2001-04-02 生まれ、基準日 2007-04-02 は 2007 年度 → 基準 2008-04-01。2008 - 2001 = 7、誕生日 4/2 は後 → 6
        self.assertEqual(school_age(datetime.date(2001, 4, 2), datetime.date(2007, 4, 2)), 6)

    def test_base_date_4_1_and_4_2_boundary(self):
        # 2001-04-01 生まれ: 基準日 4/1 は 2006 年度 → 基準 2007-04-01 → 6
        self.assertEqual(school_age(datetime.date(2001, 4, 1), datetime.date(2007, 4, 1)), 6)
        # 基準日 4/2 は 2007 年度 → 基準 2008-04-01 → 2008 - 2001 = 7、誕生日 4/1 は基準日と同じ → 7
        self.assertEqual(school_age(datetime.date(2001, 4, 1), datetime.date(2007, 4, 2)), 7)
        # 2001-04-02 生まれ: 基準日 4/1 は 2006 年度 → 基準 2007-04-01 → 5（4/2 生まれは誕生日が後）
        self.assertEqual(school_age(datetime.date(2001, 4, 2), datetime.date(2007, 4, 1)), 5)
        # 基準日 4/2 は 2007 年度 → 基準 2008-04-01 → 6
        self.assertEqual(school_age(datetime.date(2001, 4, 2), datetime.date(2007, 4, 2)), 6)

    def test_leap_day_birth(self):
        # 2004-02-29 生まれ、基準日 2010-04-01 は 2009 年度 → 基準 2010-04-01。2010 - 2004 = 6、2 月の誕生日は後ではない → 6
        self.assertEqual(school_age(datetime.date(2004, 2, 29), datetime.date(2010, 4, 1)), 6)

    def test_datetime_uses_date_part_only(self):
        # 2001-04-02 23:30 生まれ、基準日 2007-04-01 00:05 → 5（時刻は無視し、日付の 4/2 と 4/1 で判定する）
        self.assertEqual(
            school_age(datetime.datetime(2001, 4, 2, 23, 30), datetime.datetime(2007, 4, 1, 0, 5)),
            5,
        )

    def test_on_before_birth_raises_value_error(self):
        # 基準日 2007-04-01 が生年月日 2007-04-02 より前なので ValueError
        with self.assertRaises(ValueError):
            school_age(datetime.date(2007, 4, 2), datetime.date(2007, 4, 1))

    def test_string_input_raises_type_error(self):
        # 生年月日が文字列なら TypeError
        with self.assertRaises(TypeError):
            school_age("2001-04-01", datetime.date(2007, 4, 1))
        # 基準日が文字列なら TypeError
        with self.assertRaises(TypeError):
            school_age(datetime.date(2001, 4, 1), "2007-04-01")


class TestSchoolStage(unittest.TestCase):
    """学校区分（school_stage）の境目を確かめるテスト。"""

    def test_boundaries(self):
        # 未就学の境目: 0 と 1
        self.assertEqual(school_stage(0), "未就学")
        self.assertEqual(school_stage(1), "小学校")
        # 小学校の終わり 6 と、中学校の始まり 7
        self.assertEqual(school_stage(6), "小学校")
        self.assertEqual(school_stage(7), "中学校")
        # 中学校の終わり 9 と、高等学校の始まり 10
        self.assertEqual(school_stage(9), "中学校")
        self.assertEqual(school_stage(10), "高等学校")
        # 高等学校の終わり 12 と、大学等の始まり 13
        self.assertEqual(school_stage(12), "高等学校")
        self.assertEqual(school_stage(13), "大学等")

    def test_non_positive_is_preschool(self):
        # 0 以下は未就学
        self.assertEqual(school_stage(-1), "未就学")
        self.assertEqual(school_stage(-5), "未就学")

    def test_non_int_raises_type_error(self):
        # 文字列・小数・None・bool は TypeError
        with self.assertRaises(TypeError):
            school_stage("1")
        with self.assertRaises(TypeError):
            school_stage(1.0)
        with self.assertRaises(TypeError):
            school_stage(None)
        with self.assertRaises(TypeError):
            school_stage(True)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数を指すことを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 学年・学校区分・学齢は、それぞれ school_grade・school_stage・school_age と同じ
        self.assertIs(日本語.学年, school_grade)
        self.assertIs(日本語.学校区分, school_stage)
        self.assertIs(日本語.学齢, school_age)

    def test_alias_call(self):
        # 2001-04-02 生まれ、基準日 2007-04-02 → 学年 1、学齢 6、学校区分は小学校
        birth = datetime.date(2001, 4, 2)
        on = datetime.date(2007, 4, 2)
        self.assertEqual(日本語.学年(birth, on), 1)
        self.assertEqual(日本語.学齢(birth, on), 6)
        self.assertEqual(日本語.学校区分(1), "小学校")


if __name__ == "__main__":
    unittest.main()
