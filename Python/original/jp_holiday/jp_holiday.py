"""日本の国民の祝日を判定する関数（標準ライブラリ datetime のみ）。

固定日・ハッピーマンデー・春分/秋分（近似式）・振替休日・国民の休日を扱う。
判定できるのは 2003〜2099 年である。2003 年は海の日（第 3 月曜日）の開始年、2099 年は対象の上限。
"""

import datetime
import functools

# 対象年の下限（これより前の年は ValueError）。海の日・敬老の日の現在の規則が成り立つ最初の年
_MIN_YEAR = 2003

# 対象年の上限（これより後の年は ValueError）
_MAX_YEAR = 2099

# 春分・秋分の近似式の基準年（1980 年からの年数で計算する）
_EQUINOX_MIN_YEAR = 1980

# 振替休日の規則が適用される最初の年
_SUBSTITUTE_START_YEAR = 1973

# 国民の休日の規則が適用される最初の年
_BETWEEN_START_YEAR = 1985

# 春分・秋分の近似式の傾き（1980 年からの年数に掛ける）
_EQUINOX_SLOPE = 0.242194

# 春分の近似式の切片
_SPRING_INTERCEPT = 20.8431

# 秋分の近似式の切片
_AUTUMN_INTERCEPT = 23.2488

# 東京オリンピック特例の日付（年 → 祝日名 → (月, 日)）
_OLYMPIC_DATES = {
    2020: {"海の日": (7, 23), "スポーツの日": (7, 24), "山の日": (8, 10)},
    2021: {"海の日": (7, 22), "スポーツの日": (7, 23), "山の日": (8, 8)},
}

# 2019 年の一度限りの祝日（年 → [((月, 日), 祝日名), ...]）
_ONE_OFF_HOLIDAYS = {
    2019: [((5, 1), "即位の日"), ((10, 22), "即位礼正殿の儀の日")],
}


# {
#   "責務": {"_check_year": "対象年が判定できる範囲内か確かめる"},
#   "処理": ["年が int かを確かめる", "2003 年より前、または 2099 年より後なら ValueError にする"],
#   "引数": {"year": "確かめる年"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "year が int でない", "ValueError": "年が 2003 年より前、または 2099 年より後"},
#   "補足": ["判定できる年は 2003〜2099 年。この範囲は春分・秋分の近似式（1980 年以降）の範囲に含まれる"]
# }
def _check_year(year) -> None:
    # bool は int の一種だが、年としては扱わない
    if not isinstance(year, int) or isinstance(year, bool):
        raise TypeError("year は int で指定してください")
    # 2002 年以前・2100 年以降は対象外（旧い年の祝日規則は扱わない）
    if not (_MIN_YEAR <= year <= _MAX_YEAR):
        raise ValueError(f"対象年は {_MIN_YEAR}〜{_MAX_YEAR} 年の範囲です: {year}")


# {
#   "責務": {"_nth_monday": "指定した月の第 n 月曜日の日付を求める"},
#   "処理": ["月初日の曜日を求める", "最初の月曜日までの日数を求める", "(n - 1) 週間を足す"],
#   "引数": {"year": "年", "month": "月（1〜12）", "n": "何番目の月曜日か（1 から始まる）"},
#   "戻り値": {"day": "第 n 月曜日の日付（datetime.date）"},
#   "エラー": {},
#   "補足": ["weekday() は月曜日が 0 のため、(0 - 月初日の曜日) を 7 で割った余りが最初の月曜日までの日数になる"]
# }
def _nth_monday(year: int, month: int, n: int) -> datetime.date:
    # 月初日を基準にする
    first = datetime.date(year, month, 1)
    # 月初日から最初の月曜日までの日数（0〜6）
    offset = (0 - first.weekday()) % 7
    # 第 n 月曜日は、最初の月曜日から (n - 1) 週間後
    return first + datetime.timedelta(days=offset + 7 * (n - 1))


# {
#   "責務": {"_equinox_day": "春分の日または秋分の日を近似式で求める"},
#   "処理": ["1980 年からの年数を求める", "近似式で日を求める", "閏年の補正として年数の 4 分の 1 を引く"],
#   "引数": {"year": "年（2003〜2099）", "is_spring": "True なら春分、False なら秋分"},
#   "戻り値": {"day": "春分または秋分の日付（datetime.date）"},
#   "エラー": {},
#   "補足": ["近似式は 1980 年以降の式で、呼び出し元は 2003〜2099 年に限って使う（範囲の検査は _check_year が行う）"]
# }
def _equinox_day(year: int, is_spring: bool) -> datetime.date:
    # 1980 年からの年数
    elapsed = year - _EQUINOX_MIN_YEAR
    # 春分と秋分で切片だけが違う
    intercept = _SPRING_INTERCEPT if is_spring else _AUTUMN_INTERCEPT
    # 正の値なので int() は切り捨てと同じ
    day = int(intercept + _EQUINOX_SLOPE * elapsed) - elapsed // 4
    month = 3 if is_spring else 9
    return datetime.date(year, month, day)


# {
#   "責務": {"_special_or_normal": "東京オリンピック特例の年なら特例日を、そうでなければ通常の日を返す"},
#   "処理": ["特例の表から日付を探す", "特例があればその日を返す", "なければ通常の日を返す"],
#   "引数": {"year": "年", "name": "祝日名", "normal": "通常の規則で求めた日付"},
#   "戻り値": {"day": "祝日の日付（datetime.date）"},
#   "エラー": {},
#   "補足": ["2020 年と 2021 年の海の日・スポーツの日・山の日だけが対象"]
# }
def _special_or_normal(year: int, name: str, normal: datetime.date) -> datetime.date:
    # 特例の表にある年・祝日なら、その月日を使う
    month_day = _OLYMPIC_DATES.get(year, {}).get(name)
    if month_day is None:
        return normal
    return datetime.date(year, month_day[0], month_day[1])


# {
#   "責務": {"_base_holidays": "年の基本の祝日（振替休日・国民の休日を除く）を日付と名前の対応で作る"},
#   "処理": ["固定日の祝日を入れる", "ハッピーマンデーを年の規則で入れる", "春分・秋分を近似式で入れる", "2019 年の一度限りの祝日を入れる"],
#   "引数": {"year": "対象の年（2003〜2099。呼び出し前に検査済みであること）"},
#   "戻り値": {"holidays": "日付をキー、祝日名を値とする辞書"},
#   "エラー": {},
#   "補足": ["振替休日と国民の休日は別の関数で作る。この関数の結果は、それらの規則の判定元になる"]
# }
def _base_holidays(year: int) -> dict:
    days = {}

    # 固定日
    days[datetime.date(year, 1, 1)] = "元日"
    days[datetime.date(year, 2, 11)] = "建国記念の日"
    # 天皇誕生日は 2020 年から 2 月 23 日、2019 年以前は 12 月 23 日
    if year >= 2020:
        days[datetime.date(year, 2, 23)] = "天皇誕生日"
    else:
        days[datetime.date(year, 12, 23)] = "天皇誕生日"
    days[datetime.date(year, 4, 29)] = "昭和の日"
    days[datetime.date(year, 5, 3)] = "憲法記念日"
    days[datetime.date(year, 5, 4)] = "みどりの日"
    days[datetime.date(year, 5, 5)] = "こどもの日"
    days[datetime.date(year, 11, 3)] = "文化の日"
    days[datetime.date(year, 11, 23)] = "勤労感謝の日"

    # 成人の日（2000 年以降は 1 月第 2 月曜日）
    if year >= 2000:
        days[_nth_monday(year, 1, 2)] = "成人の日"

    # 海の日（2003 年以降は 7 月第 3 月曜日。2020・2021 年は特例）
    if year >= 2003:
        days[_special_or_normal(year, "海の日", _nth_monday(year, 7, 3))] = "海の日"

    # 山の日（2016 年以降は 8 月 11 日。2020・2021 年は特例）
    if year >= 2016:
        days[_special_or_normal(year, "山の日", datetime.date(year, 8, 11))] = "山の日"

    # 敬老の日（9 月第 3 月曜日）
    days[_nth_monday(year, 9, 3)] = "敬老の日"

    # スポーツの日（2000 年以降は 10 月第 2 月曜日。2020・2021 年は特例）
    if year >= 2000:
        days[_special_or_normal(year, "スポーツの日", _nth_monday(year, 10, 2))] = "スポーツの日"

    # 春分の日・秋分の日（近似式）
    days[_equinox_day(year, True)] = "春分の日"
    days[_equinox_day(year, False)] = "秋分の日"

    # 2019 年の一度限りの祝日
    for (month, day), name in _ONE_OFF_HOLIDAYS.get(year, []):
        days[datetime.date(year, month, day)] = name

    return days


# {
#   "責務": {"_substitute_holidays": "日曜日に当たった祝日の振替休日を作る"},
#   "処理": ["1973 年より前なら空を返す", "日曜日の祝日ごとに、その翌日から祝日でない最初の日を求める", "その日を振替休日とする"],
#   "引数": {"year": "対象の年", "base": "基本の祝日の辞書（日付 → 名前）"},
#   "戻り値": {"holidays": "振替休日の辞書（日付 → 「振替休日」）"},
#   "エラー": {},
#   "補足": ["判定に使うのは基本の祝日だけ。振替休日同士や国民の休日は含めない"]
# }
def _substitute_holidays(year: int, base: dict) -> dict:
    result = {}
    # 振替休日の規則は 1973 年から
    if year < _SUBSTITUTE_START_YEAR:
        return result
    for day in base:
        # 日曜日（weekday() で 6）の祝日だけが対象
        if day.weekday() != 6:
            continue
        # その直後から、祝日でない最初の日を探す
        substitute = day + datetime.timedelta(days=1)
        while substitute in base:
            substitute += datetime.timedelta(days=1)
        result[substitute] = "振替休日"
    return result


# {
#   "責務": {"_between_holidays": "基本の祝日に挟まれた平日を国民の休日として作る"},
#   "処理": ["1985 年より前なら空を返す", "年の中の平日を順に調べる", "前日と翌日が基本の祝日で、その日が祝日でなければ国民の休日とする"],
#   "引数": {"year": "対象の年", "base": "基本の祝日の辞書（日付 → 名前）"},
#   "戻り値": {"holidays": "国民の休日の辞書（日付 → 「国民の休日」）"},
#   "エラー": {},
#   "補足": ["平日は月曜日から金曜日（weekday() で 0〜4）。年をまたぐ判定はしない（年の初日と末日は対象外）"]
# }
def _between_holidays(year: int, base: dict) -> dict:
    result = {}
    # 国民の休日の規則は 1985 年から
    if year < _BETWEEN_START_YEAR:
        return result
    one_day = datetime.timedelta(days=1)
    day = datetime.date(year, 1, 2)
    last = datetime.date(year, 12, 30)
    while day <= last:
        # 平日で、前後が基本の祝日なら国民の休日
        if (
            day.weekday() < 5
            and day not in base
            and (day - one_day) in base
            and (day + one_day) in base
        ):
            result[day] = "国民の休日"
        day += one_day
    return result


# {
#   "責務": {"_holiday_map": "年の全ての祝日（振替休日・国民の休日を含む）を日付と名前の対応で作る"},
#   "処理": ["年を検査する", "基本の祝日を作る", "振替休日を基本の祝日の後ろに足す", "国民の休日を足す"],
#   "引数": {"year": "対象の年（2003〜2099 年）"},
#   "戻り値": {"holidays": "日付をキー、祝日名を値とする辞書（呼び出し側は変更しないこと）"},
#   "エラー": {"TypeError": "year が int でない", "ValueError": "年が判定できる範囲外"},
#   "補足": ["同じ日に複数の祝日が当たる時は、基本の祝日、振替休日、国民の休日の順で名前を残す", "年単位で結果をキャッシュする"]
# }
@functools.lru_cache(maxsize=256)
def _holiday_map(year: int) -> dict:
    # 範囲外の年はここで止める（キャッシュされない）
    _check_year(year)
    base = _base_holidays(year)
    merged = dict(base)
    # 同じ日の名前は先に入った基本の祝日を優先する
    for day, name in _substitute_holidays(year, base).items():
        merged.setdefault(day, name)
    for day, name in _between_holidays(year, base).items():
        merged.setdefault(day, name)
    return merged


# {
#   "責務": {"_to_date": "判定に使う日付を datetime.date に揃える"},
#   "処理": ["datetime.datetime なら日付部分を取り出す", "datetime.date ならそのまま返す", "それ以外は TypeError にする"],
#   "引数": {"value": "日付（datetime.date または datetime.datetime）"},
#   "戻り値": {"day": "日付（datetime.date）"},
#   "エラー": {"TypeError": "value が日付の型でない"},
#   "補足": ["datetime.datetime は datetime.date の子クラスなので、先に判定する"]
# }
def _to_date(value) -> datetime.date:
    # 時刻付きの値は日付部分だけを使う
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    raise TypeError("date は datetime.date で指定してください")


# {
#   "責務": {"is_holiday": "指定日が国民の祝日（振替休日・国民の休日を含む）かを判定する"},
#   "処理": ["日付を datetime.date に揃える", "その年の祝日の表を作る（キャッシュ）", "表に日付があるかを返す"],
#   "引数": {"date": "判定する日付（datetime.date または datetime.datetime）"},
#   "戻り値": {"result": "祝日なら True、そうでなければ False"},
#   "エラー": {"TypeError": "date が日付の型でない", "ValueError": "年が判定できる範囲外（2002 年以前、または 2100 年以降）"},
#   "補足": ["判定できるのは 2003〜2099 年。2003 年より前は海の日などの現在の規則が成り立たないため扱わない"]
# }
def is_holiday(date) -> bool:
    day = _to_date(date)
    return day in _holiday_map(day.year)


# {
#   "責務": {"holiday_name": "指定日の祝日名を返す"},
#   "処理": ["日付を datetime.date に揃える", "その年の祝日の表から名前を探す", "なければ None を返す"],
#   "引数": {"date": "判定する日付（datetime.date または datetime.datetime）"},
#   "戻り値": {"name": "祝日の名前（例: 元日）。祝日でなければ None"},
#   "エラー": {"TypeError": "date が日付の型でない", "ValueError": "年が判定できる範囲外（2002 年以前、または 2100 年以降）"},
#   "補足": ["同じ日に複数の祝日が当たる場合は、基本の祝日、振替休日、国民の休日の順に名前を返す"]
# }
def holiday_name(date):
    day = _to_date(date)
    return _holiday_map(day.year).get(day)


# {
#   "責務": {"holidays_in_year": "指定年の祝日を日付順の一覧で返す"},
#   "処理": ["その年の祝日の表を作る（キャッシュ）", "日付順に並べる", "(日付, 名前) のリストにする"],
#   "引数": {"year": "対象の年（2003〜2099 年）"},
#   "戻り値": {"holidays": "(datetime.date, 祝日名) の組のリスト（日付の昇順）"},
#   "エラー": {"TypeError": "year が int でない", "ValueError": "年が判定できる範囲外（2002 年以前、または 2100 年以降）"},
#   "補足": ["返すリストは毎回新しく作るため、呼び出し側で変更しても表には影響しない"]
# }
def holidays_in_year(year: int) -> list:
    return sorted(_holiday_map(year).items())
