"""jp_holiday の unittest。固定日・ハッピーマンデー・特例・春分秋分・振替休日・国民の休日・範囲外の ValueError を確かめる。"""

import datetime
import unittest

import jp_holiday as jh
import 日本語 as alias


# {
#   "責務": {"HolidayTestBase": "テストで使う日付の作成を共通化する"},
#   "処理": ["年・月・日から datetime.date を作る補助を提供する"],
#   "フィールド": {}
# }
class HolidayTestBase(unittest.TestCase):
    # 日付の作成を短くするための基底クラス

    # {
    #   "責務": {"day": "年・月・日から日付を作る補助"},
    #   "処理": ["datetime.date を作って返す"],
    #   "引数": {"year": "年", "month": "月", "d": "日"},
    #   "戻り値": {"day": "datetime.date"},
    #   "エラー": {},
    #   "補足": ["テストの読みやすさのための補助"]
    # }
    def day(self, year, month, d):
        # 指定した日付を返す
        return datetime.date(year, month, d)


# {
#   "責務": {"FixedDateTests": "固定日の祝日を確かめる"},
#   "処理": ["元日・建国記念の日などの固定日を確かめる", "祝日でない日を確かめる"],
#   "フィールド": {}
# }
class FixedDateTests(HolidayTestBase):
    # 毎年同じ日付の祝日のテストクラス

    # {
    #   "責務": {"test_fixed_dates_2026": "2026 年の固定日の祝日を確かめる"},
    #   "処理": ["固定日の祝日の名前を確かめる", "祝日でない日を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_fixed_dates_2026(self):
        # 2026 年の代表的な固定日の名前
        cases = {
            (1, 1): "元日",
            (2, 11): "建国記念の日",
            (2, 23): "天皇誕生日",
            (4, 29): "昭和の日",
            (5, 3): "憲法記念日",
            (5, 4): "みどりの日",
            (5, 5): "こどもの日",
            (11, 3): "文化の日",
            (11, 23): "勤労感謝の日",
        }
        for (month, d), name in cases.items():
            with self.subTest(month=month, day=d):
                self.assertTrue(jh.is_holiday(self.day(2026, month, d)))
                self.assertEqual(jh.holiday_name(self.day(2026, month, d)), name)

    # {
    #   "責務": {"test_not_holiday": "祝日でない日が False になることを確かめる"},
    #   "処理": ["普通の平日と土曜日を判定する", "祝日でないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_not_holiday(self):
        # 2026 年 6 月 1 日（月）は祝日でない
        self.assertFalse(jh.is_holiday(self.day(2026, 6, 1)))
        self.assertIsNone(jh.holiday_name(self.day(2026, 6, 1)))

    # {
    #   "責務": {"test_datetime_accepted": "datetime.datetime も日付として判定できることを確かめる"},
    #   "処理": ["時刻付きの値で祝日を判定する", "結果が日付の場合と同じになることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_datetime_accepted(self):
        # 時刻を付けても日付部分で判定する
        self.assertTrue(jh.is_holiday(datetime.datetime(2026, 1, 1, 9, 30)))
        self.assertEqual(jh.holiday_name(datetime.datetime(2026, 1, 1, 9, 30)), "元日")


# {
#   "責務": {"HappyMondayTests": "ハッピーマンデーの祝日の日付を確かめる"},
#   "処理": ["成人の日・海の日・敬老の日・スポーツの日の年ごとの日付を確かめる"],
#   "フィールド": {}
# }
class HappyMondayTests(HolidayTestBase):
    # 第 n 月曜日の祝日のテストクラス

    # {
    #   "責務": {"test_happy_monday_2019": "2019 年のハッピーマンデーの日付を確かめる"},
    #   "処理": ["成人の日・海の日・敬老の日・スポーツの日を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_happy_monday_2019(self):
        # 2019 年の第 n 月曜日の祝日
        self.assertEqual(jh.holiday_name(self.day(2019, 1, 14)), "成人の日")
        self.assertEqual(jh.holiday_name(self.day(2019, 7, 15)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2019, 9, 16)), "敬老の日")
        self.assertEqual(jh.holiday_name(self.day(2019, 10, 14)), "スポーツの日")

    # {
    #   "責務": {"test_happy_monday_2024": "2024 年のハッピーマンデーの日付を確かめる"},
    #   "処理": ["4 つの祝日の日付を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_happy_monday_2024(self):
        # 2024 年の第 n 月曜日の祝日
        self.assertEqual(jh.holiday_name(self.day(2024, 1, 8)), "成人の日")
        self.assertEqual(jh.holiday_name(self.day(2024, 7, 15)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2024, 9, 16)), "敬老の日")
        self.assertEqual(jh.holiday_name(self.day(2024, 10, 14)), "スポーツの日")

    # {
    #   "責務": {"test_happy_monday_2025": "2025 年のハッピーマンデーの日付を確かめる"},
    #   "処理": ["4 つの祝日の日付を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_happy_monday_2025(self):
        # 2025 年の第 n 月曜日の祝日
        self.assertEqual(jh.holiday_name(self.day(2025, 1, 13)), "成人の日")
        self.assertEqual(jh.holiday_name(self.day(2025, 7, 21)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2025, 9, 15)), "敬老の日")
        self.assertEqual(jh.holiday_name(self.day(2025, 10, 13)), "スポーツの日")

    # {
    #   "責務": {"test_happy_monday_2026": "2026 年のハッピーマンデーの日付を確かめる"},
    #   "処理": ["4 つの祝日の日付を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_happy_monday_2026(self):
        # 2026 年の第 n 月曜日の祝日
        self.assertEqual(jh.holiday_name(self.day(2026, 1, 12)), "成人の日")
        self.assertEqual(jh.holiday_name(self.day(2026, 7, 20)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2026, 9, 21)), "敬老の日")
        self.assertEqual(jh.holiday_name(self.day(2026, 10, 12)), "スポーツの日")

    # {
    #   "責務": {"test_happy_monday_2003_start": "2003 年の成人の日・海の日・スポーツの日を確かめる"},
    #   "処理": ["2003 年の成人の日とスポーツの日を確かめる", "2003 年の海の日を確かめる", "2002 年は対象外であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_happy_monday_2003_start(self):
        # 2003 年は成人の日とスポーツの日が第 2 月曜日になる
        self.assertEqual(jh.holiday_name(self.day(2003, 1, 13)), "成人の日")
        self.assertEqual(jh.holiday_name(self.day(2003, 10, 13)), "スポーツの日")
        # 2003 年に海の日が始まる（第 3 月曜日）
        self.assertEqual(jh.holiday_name(self.day(2003, 7, 21)), "海の日")
        # 2002 年は対象外
        with self.assertRaises(ValueError):
            jh.holiday_name(self.day(2002, 7, 15))


# {
#   "責務": {"TokyoOlympicTests": "2020 年・2021 年の東京オリンピック特例の日付を確かめる"},
#   "処理": ["2020 年の特例を確かめる", "2021 年の特例を確かめる", "通常の日が祝日でないことを確かめる"],
#   "フィールド": {}
# }
class TokyoOlympicTests(HolidayTestBase):
    # 特例の年の祝日のテストクラス

    # {
    #   "責務": {"test_2020_special": "2020 年の特例（海の日 7/23、スポーツの日 7/24、山の日 8/10）を確かめる"},
    #   "処理": ["特例の日付の祝日名を確かめる", "通常の日（7/20）が祝日でないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_2020_special(self):
        # 2020 年の特例日
        self.assertEqual(jh.holiday_name(self.day(2020, 7, 23)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2020, 7, 24)), "スポーツの日")
        self.assertEqual(jh.holiday_name(self.day(2020, 8, 10)), "山の日")
        # 通常の海の日（7 月第 3 月曜日の 7/20）は祝日でない
        self.assertFalse(jh.is_holiday(self.day(2020, 7, 20)))

    # {
    #   "責務": {"test_2021_special": "2021 年の特例（海の日 7/22、スポーツの日 7/23、山の日 8/8）を確かめる"},
    #   "処理": ["特例の日付の祝日名を確かめる", "通常の日（7/19）が祝日でないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_2021_special(self):
        # 2021 年の特例日
        self.assertEqual(jh.holiday_name(self.day(2021, 7, 22)), "海の日")
        self.assertEqual(jh.holiday_name(self.day(2021, 7, 23)), "スポーツの日")
        self.assertEqual(jh.holiday_name(self.day(2021, 8, 8)), "山の日")
        # 通常の海の日（7 月第 3 月曜日の 7/19）は祝日でない
        self.assertFalse(jh.is_holiday(self.day(2021, 7, 19)))


# {
#   "責務": {"EquinoxTests": "春分の日・秋分の日の代表的な年の日付を確かめる"},
#   "処理": ["近似式の範囲の始まり・中ほど・終わり近くの代表年を確かめる"],
#   "フィールド": {}
# }
class EquinoxTests(HolidayTestBase):
    # 春分・秋分のテストクラス

    # {
    #   "責務": {"test_equinox_representative_years": "代表的な年の春分・秋分の日付を確かめる"},
    #   "処理": ["2003・2004・2008・2015・2020・2026 年の春分を確かめる", "同じ年の秋分を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_equinox_representative_years(self):
        # 春分の日（3 月 20 日、2015 年のみ 3 月 21 日）
        self.assertEqual(jh.holiday_name(self.day(2003, 3, 21)), "春分の日")
        self.assertEqual(jh.holiday_name(self.day(2004, 3, 20)), "春分の日")
        self.assertEqual(jh.holiday_name(self.day(2008, 3, 20)), "春分の日")
        self.assertEqual(jh.holiday_name(self.day(2015, 3, 21)), "春分の日")
        self.assertEqual(jh.holiday_name(self.day(2020, 3, 20)), "春分の日")
        self.assertEqual(jh.holiday_name(self.day(2026, 3, 20)), "春分の日")
        # 秋分の日
        self.assertEqual(jh.holiday_name(self.day(2003, 9, 23)), "秋分の日")
        self.assertEqual(jh.holiday_name(self.day(2004, 9, 23)), "秋分の日")
        self.assertEqual(jh.holiday_name(self.day(2008, 9, 23)), "秋分の日")
        self.assertEqual(jh.holiday_name(self.day(2015, 9, 23)), "秋分の日")
        self.assertEqual(jh.holiday_name(self.day(2020, 9, 22)), "秋分の日")
        self.assertEqual(jh.holiday_name(self.day(2026, 9, 23)), "秋分の日")


# {
#   "責務": {"SubstituteHolidayTests": "日曜日の祝日に伴う振替休日を確かめる"},
#   "処理": ["日曜日に当たった祝日の翌日が振替休日になることを確かめる"],
#   "フィールド": {}
# }
class SubstituteHolidayTests(HolidayTestBase):
    # 振替休日のテストクラス

    # {
    #   "責務": {"test_substitute_2026": "2026 年 5 月 3 日（日）の振替として 5 月 6 日が振替休日になることを確かめる"},
    #   "処理": ["5 月 6 日の名前を確かめる", "5 月 6 日が振替休日として一覧に含まれることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_substitute_2026(self):
        # 2026 年 5 月 6 日は振替休日
        self.assertEqual(jh.holiday_name(self.day(2026, 5, 6)), "振替休日")
        self.assertIn((self.day(2026, 5, 6), "振替休日"), jh.holidays_in_year(2026))

    # {
    #   "責務": {"test_substitute_other_years": "他の年の振替休日（2020 年・2025 年・2019 年）を確かめる"},
    #   "処理": ["2020 年 2 月 23 日（日）の翌日を確かめる", "2025 年 5 月 6 日と 11 月 24 日を確かめる", "2019 年 8 月 12 日を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_substitute_other_years(self):
        # 2020 年は天皇誕生日（2/23 日）の振替
        self.assertEqual(jh.holiday_name(self.day(2020, 2, 24)), "振替休日")
        # 2025 年はみどりの日（5/4 日）の振替。翌日の 5/5 が祝日のため 5/6
        self.assertEqual(jh.holiday_name(self.day(2025, 5, 6)), "振替休日")
        # 2025 年は勤労感謝の日（11/23 日）の振替
        self.assertEqual(jh.holiday_name(self.day(2025, 11, 24)), "振替休日")
        # 2019 年は山の日（8/11 日）の振替
        self.assertEqual(jh.holiday_name(self.day(2019, 8, 12)), "振替休日")


# {
#   "責務": {"BetweenHolidayTests": "祝日に挟まれた平日の国民の休日を確かめる"},
#   "処理": ["2 つの祝日に挟まれた平日が国民の休日になることを確かめる"],
#   "フィールド": {}
# }
class BetweenHolidayTests(HolidayTestBase):
    # 国民の休日のテストクラス

    # {
    #   "責務": {"test_between_2026": "2026 年 9 月 22 日が敬老の日と秋分の日に挟まれて国民の休日になることを確かめる"},
    #   "処理": ["9 月 22 日の名前を確かめる", "一覧に含まれることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_between_2026(self):
        # 2026 年 9 月 22 日は国民の休日
        self.assertEqual(jh.holiday_name(self.day(2026, 9, 22)), "国民の休日")
        self.assertIn((self.day(2026, 9, 22), "国民の休日"), jh.holidays_in_year(2026))

    # {
    #   "責務": {"test_between_2015_2009": "2015 年・2009 年の 9 月 22 日が国民の休日になることを確かめる"},
    #   "処理": ["2015 年の 9 月 22 日を確かめる", "2009 年の 9 月 22 日を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_between_2015_2009(self):
        # 2015 年と 2009 年も、敬老の日と秋分の日に挟まれた平日
        self.assertEqual(jh.holiday_name(self.day(2015, 9, 22)), "国民の休日")
        self.assertEqual(jh.holiday_name(self.day(2009, 9, 22)), "国民の休日")

    # {
    #   "責務": {"test_2019_one_off": "2019 年の一度限りの祝日（即位の日 5/1、即位礼正殿の儀の日 10/22）を確かめる"},
    #   "処理": ["2 つの日付の祝日名を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_2019_one_off(self):
        # 2019 年の一度限りの祝日
        self.assertEqual(jh.holiday_name(self.day(2019, 5, 1)), "即位の日")
        self.assertEqual(jh.holiday_name(self.day(2019, 10, 22)), "即位礼正殿の儀の日")
        # 2019 年の天皇誕生日は 12 月 23 日
        self.assertEqual(jh.holiday_name(self.day(2019, 12, 23)), "天皇誕生日")


# {
#   "責務": {"HolidayListTests": "年単位の祝日一覧と別名を確かめる"},
#   "処理": ["2026 年の一覧の件数と順序を確かめる", "日本語の別名が同じ関数であることを確かめる"],
#   "フィールド": {}
# }
class HolidayListTests(HolidayTestBase):
    # holidays_in_year と日本語の別名のテストクラス

    # {
    #   "責務": {"test_holidays_in_year_2026": "2026 年の祝日一覧が 18 件で、日付順に並ぶことを確かめる"},
    #   "処理": ["件数を確かめる", "先頭と末尾の要素を確かめる", "日付が昇順であることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_holidays_in_year_2026(self):
        # 基本の祝日 16 件 + 振替休日 1 件 + 国民の休日 1 件
        holidays = jh.holidays_in_year(2026)
        self.assertEqual(len(holidays), 18)
        self.assertEqual(holidays[0], (self.day(2026, 1, 1), "元日"))
        self.assertEqual(holidays[-1], (self.day(2026, 11, 23), "勤労感謝の日"))
        dates = [d for d, _ in holidays]
        self.assertEqual(dates, sorted(dates))

    # {
    #   "責務": {"test_japanese_aliases": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
    #   "処理": ["祝日か・祝日名・年の祝日一覧の参照先を確かめる", "別名で判定した結果が英語名と同じことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_japanese_aliases(self):
        # 別名は同じ関数オブジェクトを指す
        self.assertIs(alias.祝日か, jh.is_holiday)
        self.assertIs(alias.祝日名, jh.holiday_name)
        self.assertIs(alias.年の祝日一覧, jh.holidays_in_year)
        # 別名で判定した結果も同じ
        self.assertEqual(alias.祝日名(datetime.date(2026, 5, 6)), "振替休日")
        self.assertTrue(alias.祝日か(datetime.date(2026, 9, 22)))


# {
#   "責務": {"RangeErrorTests": "対象年の範囲外と型の誤りで ValueError・TypeError になることを確かめる"},
#   "処理": ["2002 年以前の年を確かめる", "2100 年以降を確かめる", "型の誤りを確かめる"],
#   "フィールド": {}
# }
class RangeErrorTests(HolidayTestBase):
    # 範囲外の年のテストクラス

    # {
    #   "責務": {"test_before_2003_raises": "2002 年以前の年が ValueError になることを確かめる"},
    #   "処理": ["is_holiday・holidays_in_year の両方で ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_before_2003_raises(self):
        # 2002 年以前は対象外
        with self.assertRaises(ValueError):
            jh.is_holiday(self.day(2002, 12, 31))
        with self.assertRaises(ValueError):
            jh.holidays_in_year(2002)
        with self.assertRaises(ValueError):
            jh.holidays_in_year(1948)
        with self.assertRaises(ValueError):
            jh.holiday_name(self.day(1979, 3, 20))

    # {
    #   "責務": {"test_after_2099_raises": "2100 年以降の年が ValueError になることを確かめる"},
    #   "処理": ["2100 年の判定と名前の取得を確かめる", "2100 年の一覧を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_after_2099_raises(self):
        # 2100 年は対象外
        with self.assertRaises(ValueError):
            jh.holidays_in_year(2100)
        with self.assertRaises(ValueError):
            jh.is_holiday(self.day(2100, 1, 1))

    # {
    #   "責務": {"test_range_edges_work": "範囲内の両端（2003 年・2099 年）が例外にならないことを確かめる"},
    #   "処理": ["2003 年と 2099 年の一覧が作れることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_range_edges_work(self):
        # 範囲内の両端は祝日を返す
        self.assertTrue(jh.is_holiday(self.day(2003, 1, 1)))
        self.assertTrue(jh.is_holiday(self.day(2099, 1, 1)))
        self.assertTrue(len(jh.holidays_in_year(2099)) > 0)

    # {
    #   "責務": {"test_type_error": "日付・年の型が正しくない時に TypeError になることを確かめる"},
    #   "処理": ["文字列の日付を渡す", "年に文字列を渡す"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_type_error(self):
        # 文字列は日付として扱わない
        with self.assertRaises(TypeError):
            jh.is_holiday("2026-01-01")
        with self.assertRaises(TypeError):
            jh.holidays_in_year("2026")


if __name__ == "__main__":
    unittest.main()
