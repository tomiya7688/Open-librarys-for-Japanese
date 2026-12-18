"""jp_business_day の unittest。営業日の判定・年末年始の境目・加算と数えるの対応・型と範囲の例外を確かめる。"""

import datetime
import os
import sys
import unittest

# jp_holiday は Python/original 直下にあるため、そのフォルダを検索パスに追加する（jp_holiday 本体は変更しない）
_ORIGINAL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ORIGINAL_DIR not in sys.path:
    sys.path.append(_ORIGINAL_DIR)

import jp_business_day as bd  # noqa: E402
import 日本語 as alias  # noqa: E402


# {
#   "責務": {"BusinessDayTestBase": "テストで使う日付の作成を共通化する"},
#   "処理": ["年・月・日から datetime.date を作る補助を提供する"],
#   "フィールド": {}
# }
class BusinessDayTestBase(unittest.TestCase):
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
#   "責務": {"IsBusinessDayTests": "営業日の判定（平日・土日・祝日）を確かめる"},
#   "処理": ["平日が営業日になることを確かめる", "土曜・日曜が営業日でないことを確かめる", "祝日が営業日でないことを確かめる"],
#   "フィールド": {}
# }
class IsBusinessDayTests(BusinessDayTestBase):
    # 営業日の判定の基本を確かめるテストクラス

    # {
    #   "責務": {"test_weekday_is_business_day": "平日（祝日でない月曜〜金曜）が営業日になることを確かめる"},
    #   "処理": ["2026 年 3 月 6 日（金）と 2026 年 2 月 12 日（木）を判定する", "True になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_weekday_is_business_day(self):
        # 祝日でない平日は営業日
        self.assertTrue(bd.is_business_day(self.day(2026, 3, 6)))
        self.assertTrue(bd.is_business_day(self.day(2026, 2, 12)))

    # {
    #   "責務": {"test_weekend_is_not_business_day": "土曜・日曜が営業日でないことを確かめる"},
    #   "処理": ["2026 年 2 月 14 日（土）と 2026 年 2 月 15 日（日）を判定する", "False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_weekend_is_not_business_day(self):
        # 土曜と日曜は営業日でない
        self.assertFalse(bd.is_business_day(self.day(2026, 2, 14)))
        self.assertFalse(bd.is_business_day(self.day(2026, 2, 15)))

    # {
    #   "責務": {"test_holiday_is_not_business_day": "祝日（平日に当たる）が営業日でないことを確かめる"},
    #   "処理": ["2026 年 2 月 11 日（建国記念の日、水）を判定する", "False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_holiday_is_not_business_day(self):
        # 平日に当たる祝日は営業日でない
        self.assertFalse(bd.is_business_day(self.day(2026, 2, 11)))

    # {
    #   "責務": {"test_substitute_holiday_is_not_business_day": "振替休日（jp_holiday の判定に従う）が営業日でないことを確かめる"},
    #   "処理": ["2026 年 5 月 6 日（振替休日、水）を判定する", "2026 年 5 月 7 日（木）を判定する", "前者は False、後者は True になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_substitute_holiday_is_not_business_day(self):
        # 振替休日は祝日と同じく営業日でない（祝日の規則は jp_holiday にある）
        self.assertFalse(bd.is_business_day(self.day(2026, 5, 6)))
        self.assertTrue(bd.is_business_day(self.day(2026, 5, 7)))


# {
#   "責務": {"YearEndTests": "年末年始（12/29〜1/3）の境目を確かめる"},
#   "処理": ["12/28 が営業日、12/29 が非営業日になることを確かめる", "1/3 が非営業日、1/4 が営業日になることを確かめる", "年末年始の中の祝日も非営業日になることを確かめる"],
#   "フィールド": {}
# }
class YearEndTests(BusinessDayTestBase):
    # 年末年始の境目（12/28・12/29・1/3・1/4）を確かめるテストクラス

    # {
    #   "責務": {"test_before_year_end_boundary": "12 月 28 日は営業日、12 月 29 日は非営業日であることを確かめる"},
    #   "処理": ["2026 年 12 月 28 日（月）を判定する", "2026 年 12 月 29 日（火）を判定する", "True と False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_before_year_end_boundary(self):
        # 年末の休業は 12/29 から
        self.assertTrue(bd.is_business_day(self.day(2026, 12, 28)))
        self.assertFalse(bd.is_business_day(self.day(2026, 12, 29)))

    # {
    #   "責務": {"test_after_new_year_boundary": "1 月 3 日は非営業日、1 月 4 日は営業日であることを確かめる"},
    #   "処理": ["2024 年 1 月 3 日（水）を判定する", "2024 年 1 月 4 日（木）を判定する", "False と True になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_after_new_year_boundary(self):
        # 年始の休業は 1/3 まで
        self.assertFalse(bd.is_business_day(self.day(2024, 1, 3)))
        self.assertTrue(bd.is_business_day(self.day(2024, 1, 4)))

    # {
    #   "責務": {"test_year_end_inside_range": "年末年始の期間の中の平日（祝日でない日）が非営業日になることを確かめる"},
    #   "処理": ["2023 年 12 月 29 日（金）を判定する", "2024 年 1 月 2 日（火）を判定する", "2023 年 12 月 28 日（木）を判定する", "前の 2 つは False、最後は True になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_year_end_inside_range(self):
        # 年末年始は祝日でなくても休業
        self.assertFalse(bd.is_business_day(self.day(2023, 12, 29)))
        self.assertFalse(bd.is_business_day(self.day(2024, 1, 2)))
        self.assertTrue(bd.is_business_day(self.day(2023, 12, 28)))

    # {
    #   "責務": {"test_new_year_holiday_is_not_business_day": "年末年始に当たる元日が非営業日であることを確かめる"},
    #   "処理": ["2027 年 1 月 1 日（元日、金）を判定する", "False になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_new_year_holiday_is_not_business_day(self):
        # 元日は祝日でもあり年始の休業でもある
        self.assertFalse(bd.is_business_day(self.day(2027, 1, 1)))


# {
#   "責務": {"AddBusinessDaysTests": "営業日の加算（前後・連休・年末年始をまたぐ場合）を確かめる"},
#   "処理": ["平日の加算を確かめる", "金曜日からの加算を確かめる", "連休・年末年始をまたぐ加算を確かめる", "負の n で前に戻ることを確かめる"],
#   "フィールド": {}
# }
class AddBusinessDaysTests(BusinessDayTestBase):
    # 営業日の加算を確かめるテストクラス

    # {
    #   "責務": {"test_add_on_weekdays": "平日からの加算が次の営業日になることを確かめる"},
    #   "処理": ["2026 年 2 月 10 日（火）の 1 営業日後は 2 月 12 日（木）になることを確かめる（11 日は祝日）", "n が 0 なら基準日をそのまま返すことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_on_weekdays(self):
        # 祝日の 2/11 を飛ばして次の営業日になる
        self.assertEqual(bd.add_business_days(self.day(2026, 2, 10), 1), self.day(2026, 2, 12))
        # 0 営業日後は基準日そのもの
        self.assertEqual(bd.add_business_days(self.day(2026, 2, 10), 0), self.day(2026, 2, 10))

    # {
    #   "責務": {"test_add_from_friday": "金曜日からの加算が週末を飛ばして月曜日になることを確かめる"},
    #   "処理": ["2026 年 3 月 6 日（金）の 1 営業日後は 3 月 9 日（月）になることを確かめる", "2 営業日後は 3 月 10 日（火）になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_from_friday(self):
        # 土日を飛ばす
        self.assertEqual(bd.add_business_days(self.day(2026, 3, 6), 1), self.day(2026, 3, 9))
        self.assertEqual(bd.add_business_days(self.day(2026, 3, 6), 2), self.day(2026, 3, 10))

    # {
    #   "責務": {"test_add_from_saturday": "土曜日からの加算が翌週の営業日になることを確かめる"},
    #   "処理": ["2026 年 3 月 7 日（土）の 1 営業日後は 3 月 9 日（月）になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_from_saturday(self):
        # 基準日が休日でも数えない日は同じように進む
        self.assertEqual(bd.add_business_days(self.day(2026, 3, 7), 1), self.day(2026, 3, 9))

    # {
    #   "責務": {"test_add_across_golden_week": "連休（祝日と振替休日）をまたぐ加算を確かめる"},
    #   "処理": ["2026 年 5 月 1 日（金）の 1 営業日後は 5 月 7 日（木）になることを確かめる（5/2〜5/6 は非営業日）"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_across_golden_week(self):
        # 連休の 5 日間を飛ばす
        self.assertEqual(bd.add_business_days(self.day(2026, 5, 1), 1), self.day(2026, 5, 7))

    # {
    #   "責務": {"test_add_across_year_end": "年末年始をまたぐ加算を確かめる"},
    #   "処理": ["2026 年 12 月 28 日（月）の 1 営業日後は 2027 年 1 月 4 日（月）になることを確かめる（12/29〜1/3 と元日は非営業日）"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_across_year_end(self):
        # 年末年始の 7 日間を飛ばす
        self.assertEqual(bd.add_business_days(self.day(2026, 12, 28), 1), self.day(2027, 1, 4))

    # {
    #   "責務": {"test_add_negative_goes_back": "負の n で前の営業日に戻ることを確かめる"},
    #   "処理": ["2026 年 3 月 9 日（月）の -1 営業日後は 3 月 6 日（金）になることを確かめる", "2024 年 1 月 4 日（木）の -1 営業日後は 2023 年 12 月 28 日（木）になることを確かめる（年末年始を飛ばす）"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_add_negative_goes_back(self):
        # 週末を飛ばして前に戻る
        self.assertEqual(bd.add_business_days(self.day(2026, 3, 9), -1), self.day(2026, 3, 6))
        # 年始の休業を飛ばして前に戻る
        self.assertEqual(bd.add_business_days(self.day(2024, 1, 4), -1), self.day(2023, 12, 28))


# {
#   "責務": {"CountBusinessDaysTests": "営業日の数え方（両端の扱い）を確かめる"},
#   "処理": ["開始日を数えないことを確かめる", "終了日を数えることを確かめる", "週・連休をまたぐ数え方を確かめる", "加算と数えるの対応を確かめる", "start > end の例外を確かめる"],
#   "フィールド": {}
# }
class CountBusinessDaysTests(BusinessDayTestBase):
    # 営業日の数え方を確かめるテストクラス

    # {
    #   "責務": {"test_same_day_is_zero": "開始日と終了日が同じなら 0 になることを確かめる"},
    #   "処理": ["同じ平日を渡して 0 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_day_is_zero(self):
        # 開始日は数えないので 0
        self.assertEqual(bd.count_business_days(self.day(2026, 3, 9), self.day(2026, 3, 9)), 0)

    # {
    #   "責務": {"test_start_excluded_end_included": "開始日を数えず、終了日を数えることを確かめる"},
    #   "処理": ["3 月 6 日（金）から 3 月 9 日（月）までは 1 になることを確かめる", "3 月 8 日（日）から 3 月 9 日（月）までは 1 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_start_excluded_end_included(self):
        # 金曜日の次の月曜だけが数えられる
        self.assertEqual(bd.count_business_days(self.day(2026, 3, 6), self.day(2026, 3, 9)), 1)
        # 日曜から月曜まで（開始日の日曜は数えない）
        self.assertEqual(bd.count_business_days(self.day(2026, 3, 8), self.day(2026, 3, 9)), 1)

    # {
    #   "責務": {"test_count_one_full_week": "金曜日から次の金曜日までの営業日数が 5 になることを確かめる"},
    #   "処理": ["3 月 6 日（金）から 3 月 13 日（金）までを数えて 5 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_count_one_full_week(self):
        # 月曜〜金曜の 5 日
        self.assertEqual(bd.count_business_days(self.day(2026, 3, 6), self.day(2026, 3, 13)), 5)

    # {
    #   "責務": {"test_count_across_golden_week": "連休をまたぐ数え方を確かめる"},
    #   "処理": ["2026 年 5 月 1 日（金）から 5 月 7 日（木）までは 1 になることを確かめる（5/2〜5/6 は非営業日）"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_count_across_golden_week(self):
        # 連休の日は数えない
        self.assertEqual(bd.count_business_days(self.day(2026, 5, 1), self.day(2026, 5, 7)), 1)

    # {
    #   "責務": {"test_count_matches_add": "count_business_days の結果を add_business_days に渡すと同じ n に戻ることを確かめる"},
    #   "処理": ["複数の基準日と n（0 以上）の組で count(start, add(start, n)) == n を確かめる", "営業日の基準日と n（1 以上）の組で count(add(start, -n), start) == n を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_count_matches_add(self):
        # 週末・祝日・年末年始・連休を含む基準日を使う
        starts = [
            self.day(2026, 2, 10),
            self.day(2026, 2, 14),
            self.day(2026, 3, 6),
            self.day(2026, 5, 1),
            self.day(2026, 12, 28),
            self.day(2026, 12, 30),
        ]
        for start in starts:
            for n in range(0, 8):
                end = bd.add_business_days(start, n)
                self.assertEqual(bd.count_business_days(start, end), n, f"start={start}, n={n}")
        # 負の方向は、基準日が営業日の時に対応する（非営業日からは成り立たない）
        for start in [self.day(2026, 3, 6), self.day(2026, 3, 9), self.day(2024, 1, 4)]:
            self.assertTrue(bd.is_business_day(start))
            for n in range(1, 6):
                back = bd.add_business_days(start, -n)
                self.assertEqual(bd.count_business_days(back, start), n, f"start={start}, n={n}")

    # {
    #   "責務": {"test_start_after_end_raises": "開始日が終了日より後なら ValueError になることを確かめる"},
    #   "処理": ["3 月 9 日から 3 月 6 日を渡して ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {"ValueError": "start が end より後"}
    # }
    def test_start_after_end_raises(self):
        # 逆順は ValueError
        with self.assertRaises(ValueError):
            bd.count_business_days(self.day(2026, 3, 9), self.day(2026, 3, 6))


# {
#   "責務": {"InputErrorTests": "型の誤りと対応年の範囲外の例外を確かめる"},
#   "処理": ["文字列・datetime.datetime などの型エラーを確かめる", "n の型（float・bool）のエラーを確かめる", "2003〜2099 年の範囲外の ValueError を確かめる"],
#   "フィールド": {}
# }
class InputErrorTests(BusinessDayTestBase):
    # 入力の誤りに対する例外を確かめるテストクラス

    # {
    #   "責務": {"test_date_must_be_date": "日付の引数が datetime.date でないと TypeError になることを確かめる"},
    #   "処理": ["文字列を渡す", "datetime.datetime を渡す", "どちらも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {"TypeError": "date が datetime.date でない"}
    # }
    def test_date_must_be_date(self):
        # 文字列は受け付けない
        with self.assertRaises(TypeError):
            bd.is_business_day("2026-03-06")
        # 時刻付きの datetime も受け付けない
        with self.assertRaises(TypeError):
            bd.is_business_day(datetime.datetime(2026, 3, 6, 10, 0))
        with self.assertRaises(TypeError):
            bd.add_business_days(datetime.datetime(2026, 3, 6, 10, 0), 1)
        with self.assertRaises(TypeError):
            bd.count_business_days(datetime.datetime(2026, 3, 6, 10, 0), self.day(2026, 3, 9))
        with self.assertRaises(TypeError):
            bd.count_business_days(self.day(2026, 3, 6), datetime.datetime(2026, 3, 9, 10, 0))

    # {
    #   "責務": {"test_n_must_be_int": "n が int でないと TypeError になることを確かめる"},
    #   "処理": ["float を渡す", "文字列を渡す", "bool を渡す", "いずれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {"TypeError": "n が int でない、または bool である"}
    # }
    def test_n_must_be_int(self):
        # 小数は受け付けない
        with self.assertRaises(TypeError):
            bd.add_business_days(self.day(2026, 3, 6), 1.0)
        # 文字列は受け付けない
        with self.assertRaises(TypeError):
            bd.add_business_days(self.day(2026, 3, 6), "1")
        # bool は int の子クラスだが、TypeError にする
        with self.assertRaises(TypeError):
            bd.add_business_days(self.day(2026, 3, 6), True)

    # {
    #   "責務": {"test_out_of_range_raises_value_error": "対応年（2003〜2099 年）の範囲外で ValueError になることを確かめる"},
    #   "処理": ["2002 年 12 月 31 日と 2100 年 1 月 4 日の判定を試す", "2099 年 12 月 31 日からの加算で 2100 年に入る場合を試す", "基準日が範囲外の加算（n が 0 でも）を試す", "数える範囲に範囲外の日がある場合を試す", "いずれも ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "エラー": {"ValueError": "年が 2003〜2099 年の範囲外"}
    # }
    def test_out_of_range_raises_value_error(self):
        # 範囲外の判定
        with self.assertRaises(ValueError):
            bd.is_business_day(self.day(2002, 12, 31))
        with self.assertRaises(ValueError):
            bd.is_business_day(self.day(2100, 1, 4))
        # 2100 年に入る加算
        with self.assertRaises(ValueError):
            bd.add_business_days(self.day(2099, 12, 31), 1)
        # n が 0 でも基準日が範囲外なら ValueError
        with self.assertRaises(ValueError):
            bd.add_business_days(self.day(2002, 12, 31), 0)
        # 数える範囲が範囲外にまたがる場合
        with self.assertRaises(ValueError):
            bd.count_business_days(self.day(2002, 12, 31), self.day(2003, 1, 2))
        with self.assertRaises(ValueError):
            bd.count_business_days(self.day(2099, 12, 30), self.day(2100, 1, 1))

    # {
    #   "責務": {"test_range_edges_are_ok": "対応年の両端（2003 年・2099 年）の内側は例外にならないことを確かめる"},
    #   "処理": ["2003 年 1 月 1 日（元日、水）が非営業日であることを確かめる", "2099 年 12 月 28 日を判定して例外にならないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_range_edges_are_ok(self):
        # 2003 年の元日は祝日かつ年末年始
        self.assertFalse(bd.is_business_day(self.day(2003, 1, 1)))
        # 2099 年の末尾に近い日は判定でき、例外にならない（結果の値は見ず、例外がないことだけを確かめる）
        bd.is_business_day(self.day(2099, 12, 28))


# {
#   "責務": {"JapaneseAliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["別名の関数オブジェクトが同一であることを確かめる", "別名で呼んだ結果が英語名と一致することを確かめる"],
#   "フィールド": {}
# }
class JapaneseAliasTests(BusinessDayTestBase):
    # 日本語の別名を確かめるテストクラス

    # {
    #   "責務": {"test_aliases_are_same_functions": "日本語の別名が英語名と同じ関数であることを確かめる"},
    #   "処理": ["営業日か・営業日を加算・営業日数の 3 つを比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_functions(self):
        # 別名は同じ関数オブジェクト
        self.assertIs(alias.営業日か, bd.is_business_day)
        self.assertIs(alias.営業日を加算, bd.add_business_days)
        self.assertIs(alias.営業日数, bd.count_business_days)

    # {
    #   "責務": {"test_alias_results": "別名で呼んだ結果が英語名と一致することを確かめる"},
    #   "処理": ["営業日か で 2026 年 3 月 6 日を判定する", "営業日を加算 で 2026 年 3 月 6 日の 1 営業日後を求める", "営業日数 で 2026 年 3 月 6 日から 3 月 9 日までを数える"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_results(self):
        # 日本語の別名で同じ結果になる
        self.assertTrue(alias.営業日か(self.day(2026, 3, 6)))
        self.assertEqual(alias.営業日を加算(self.day(2026, 3, 6), 1), self.day(2026, 3, 9))
        self.assertEqual(alias.営業日数(self.day(2026, 3, 6), self.day(2026, 3, 9)), 1)


if __name__ == "__main__":
    unittest.main()
