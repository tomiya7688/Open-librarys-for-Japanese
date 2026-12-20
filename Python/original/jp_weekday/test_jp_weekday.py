"""jp_weekday の単体テスト（unittest）。

期待値は、設計書の規則（曜日の名前は日〜土、判定は isoweekday）から手計算した値だけを書く。
2026-12-20 が日曜であることは、datetime.date(2026, 12, 20).isoweekday() が 7 であることで確かめた。
"""

import datetime
import unittest

from jp_weekday import is_weekend, weekday_ja
import 日本語

# 2026-12-14（月）から 2026-12-20（日）までの 1 週間（月曜から日曜の順）
WEEK = [datetime.date(2026, 12, d) for d in range(14, 21)]


class TestWeekdayJa(unittest.TestCase):
    """曜日の日本語表記（weekday_ja）を確かめるテスト。"""

    def test_sunday_short_and_long(self):
        # 2026-12-20 は日曜。短い形式は「日」、長い形式は「日曜日」
        day = datetime.date(2026, 12, 20)
        self.assertEqual(weekday_ja(day), "日")
        self.assertEqual(weekday_ja(day, long=True), "日曜日")

    def test_long_false_explicit(self):
        # long=False を明示しても短い形式になる
        self.assertEqual(weekday_ja(datetime.date(2026, 12, 20), long=False), "日")

    def test_week_order_short(self):
        # 1 週間の 7 日が、月火水木金土日の順に出る
        names = [weekday_ja(d) for d in WEEK]
        self.assertEqual(names, ["月", "火", "水", "木", "金", "土", "日"])

    def test_week_order_long(self):
        # 長い形式でも同じ順で「曜日」が付く
        names = [weekday_ja(d, long=True) for d in WEEK]
        self.assertEqual(
            names,
            ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"],
        )

    def test_datetime_uses_date_part(self):
        # datetime.datetime は日付部分だけを使う（時刻が変わっても同じ曜日）
        self.assertEqual(weekday_ja(datetime.datetime(2026, 12, 20, 0, 0)), "日")
        self.assertEqual(weekday_ja(datetime.datetime(2026, 12, 20, 23, 59)), "日")
        self.assertEqual(
            weekday_ja(datetime.datetime(2026, 12, 14, 12, 30), long=True), "月曜日"
        )


class TestIsWeekend(unittest.TestCase):
    """週末の判定（is_weekend）を確かめるテスト。"""

    def test_saturday_and_sunday_are_weekend(self):
        # 2026-12-19 は土曜、2026-12-20 は日曜。どちらも True
        self.assertTrue(is_weekend(datetime.date(2026, 12, 19)))
        self.assertTrue(is_weekend(datetime.date(2026, 12, 20)))

    def test_weekday_is_not_weekend(self):
        # 2026-12-14（月）から 2026-12-18（金）までの平日は False
        for d in range(14, 19):
            self.assertFalse(is_weekend(datetime.date(2026, 12, d)))

    def test_week_pattern(self):
        # 1 週間のうち、土曜と日曜だけが True
        flags = [is_weekend(d) for d in WEEK]
        self.assertEqual(flags, [False, False, False, False, False, True, True])

    def test_datetime_uses_date_part(self):
        # datetime.datetime も日付部分で判定する
        self.assertTrue(is_weekend(datetime.datetime(2026, 12, 19, 10, 0)))
        self.assertFalse(is_weekend(datetime.datetime(2026, 12, 18, 23, 59)))


class TestTypeErrors(unittest.TestCase):
    """型が違う入力と、long の型の誤りが TypeError になることを確かめるテスト。"""

    def test_weekday_ja_rejects_non_date(self):
        # 文字列・整数・None は date でないので TypeError
        for bad in ("2026-12-20", 20261220, None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    weekday_ja(bad)

    def test_is_weekend_rejects_non_date(self):
        # 文字列・整数・None は date でないので TypeError
        for bad in ("2026-12-20", 20261220, None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    is_weekend(bad)

    def test_long_must_be_bool(self):
        # long に bool 以外（整数 1、文字列、None）を渡すと TypeError
        day = datetime.date(2026, 12, 20)
        for bad in (1, 0, "True", None):
            with self.subTest(long=bad):
                with self.assertRaises(TypeError):
                    weekday_ja(day, long=bad)


class TestJapaneseAliases(unittest.TestCase):
    """日本語の別名（日本語.py）が英語名と同じ関数であることを確かめるテスト。"""

    def test_aliases_are_same_functions(self):
        # 別名は英語名と同じ関数オブジェクトを指す
        self.assertIs(日本語.曜日, weekday_ja)
        self.assertIs(日本語.週末か, is_weekend)

    def test_alias_result(self):
        # 別名で呼んでも結果は同じ
        self.assertEqual(日本語.曜日(datetime.date(2026, 12, 20)), "日")
        self.assertEqual(日本語.曜日(datetime.date(2026, 12, 20), True), "日曜日")
        self.assertTrue(日本語.週末か(datetime.date(2026, 12, 19)))


if __name__ == "__main__":
    unittest.main()
