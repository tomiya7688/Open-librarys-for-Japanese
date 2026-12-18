"""日本の営業日（土曜・日曜・祝日・年末年始を除いた日）を判定し、営業日を加算・数える関数（標準ライブラリと jp_holiday だけを使う）。

祝日の判定は jp_holiday.is_holiday を使い、祝日の規則はこのファイルに重複して書かない。
"""

import datetime

from jp_holiday import is_holiday

# 年末年始の始まりの月（12 月）。この月は 29 日以降を休業日とする
_YEAR_END_MONTH = 12
# 年末の休業が始まる日（12 月 29 日）
_YEAR_END_FIRST_DAY = 29
# 年始の休業が終わる日（1 月 3 日）
_NEW_YEAR_LAST_DAY = 3


# {
#   "責務": {"_require_date": "引数が datetime.date（時刻なしの日付）であることを確かめる"},
#   "処理": ["datetime.datetime なら TypeError にする", "datetime.date でないなら TypeError にする", "そのまま返す"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"day": "確かめた datetime.date"},
#   "エラー": {"TypeError": "value が datetime.date でない、または datetime.datetime である"},
#   "補足": ["datetime.datetime は datetime.date の子クラスなので、先に除外する"]
# }
def _require_date(value) -> datetime.date:
    # 時刻付きの値は受け付けない（日付の境界がずれるため）
    if isinstance(value, datetime.datetime) or not isinstance(value, datetime.date):
        raise TypeError("date は datetime.date で指定してください（datetime.datetime は不可）")
    return value


# {
#   "責務": {"_require_int": "引数が int であることを確かめる（bool は除く）"},
#   "処理": ["bool なら TypeError にする", "int でなければ TypeError にする", "そのまま返す"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"number": "確かめた int"},
#   "エラー": {"TypeError": "value が int でない、または bool である"},
#   "補足": ["bool は int の子クラスなので、先に除外する"]
# }
def _require_int(value) -> int:
    # True や False を 1 や 0 として扱わないようにする
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("n は int で指定してください（bool は不可）")
    return value


# {
#   "責務": {"_check_year_range": "日付の年が判定できる範囲か確かめる"},
#   "処理": ["jp_holiday.is_holiday を呼ぶ", "範囲外なら jp_holiday の ValueError がそのまま出る"],
#   "引数": {"day": "確かめる日付（datetime.date）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"ValueError": "年が 2003〜2099 年の範囲外（jp_holiday の例外をそのまま送出）"},
#   "補足": ["結果は使わない。範囲外の入力を結果に関係なく確実に知らせるための呼び出し"]
# }
def _check_year_range(day: datetime.date) -> None:
    # 戻り値は使わず、範囲外なら例外を出させる
    is_holiday(day)


# {
#   "責務": {"_is_year_end_holiday": "年末年始（12 月 29 日〜1 月 3 日）の日かを判定する"},
#   "処理": ["12 月 29 日以降なら True にする", "1 月 3 日以前なら True にする", "それ以外は False にする"],
#   "引数": {"day": "判定する日付（datetime.date）"},
#   "戻り値": {"result": "年末年始なら True、そうでなければ False"},
#   "エラー": {},
#   "補足": ["年末年始は一般的な取引の慣行に基づく規則で、法律で定められた祝日ではない"]
# }
def _is_year_end_holiday(day: datetime.date) -> bool:
    # 12 月 29 日から 12 月 31 日まで
    if day.month == _YEAR_END_MONTH and day.day >= _YEAR_END_FIRST_DAY:
        return True
    # 1 月 1 日から 1 月 3 日まで
    if day.month == 1 and day.day <= _NEW_YEAR_LAST_DAY:
        return True
    return False


# {
#   "責務": {"is_business_day": "指定日が営業日（土日・祝日・年末年始でない日）かを判定する"},
#   "処理": ["日付を確かめる", "祝日なら False にする（範囲外は jp_holiday の ValueError）", "土曜・日曜なら False にする", "年末年始なら False にする", "それ以外は True にする"],
#   "引数": {"date": "判定する日付（datetime.date のみ）"},
#   "戻り値": {"result": "営業日なら True、そうでなければ False"},
#   "エラー": {"TypeError": "date が datetime.date でない、または datetime.datetime である", "ValueError": "年が 2003〜2099 年の範囲外"},
#   "補足": ["祝日の判定を先に行うため、週末の日付でも範囲外なら ValueError になる", "年末年始は 12/29〜1/3 の一般的な慣行に基づく"]
# }
def is_business_day(date) -> bool:
    day = _require_date(date)
    # 祝日の判定を先に行い、範囲外の年は必ず ValueError を出す
    if is_holiday(day):
        return False
    # 土曜（5）と日曜（6）は営業日でない
    if day.weekday() >= 5:
        return False
    if _is_year_end_holiday(day):
        return False
    return True


# {
#   "責務": {"add_business_days": "基準日から n 営業日後（n が負なら前）の日付を返す"},
#   "処理": ["日付と n を確かめる", "n が 0 なら基準日をそのまま返す", "1 日ずつ進み、営業日になるたびに残りを 1 減らす", "残りが 0 になった日を返す"],
#   "引数": {"date": "基準日（datetime.date のみ）", "n": "加算する営業日数（int のみ。負なら前に戻る）"},
#   "戻り値": {"result": "n 営業日後（負なら前）の日付（datetime.date）"},
#   "エラー": {"TypeError": "date が datetime.date でない、または n が int でない（bool も不可）", "ValueError": "年が 2003〜2099 年の範囲外"},
#   "補足": ["基準日自体は数えない", "n が 0 でも基準日の年が範囲内かを確かめる"]
# }
def add_business_days(date, n: int) -> datetime.date:
    day = _require_date(date)
    count = _require_int(n)
    # 範囲外の基準日を n が 0 でも通さない
    _check_year_range(day)
    if count == 0:
        return day
    # 前に戻る時は 1 日ずつ減らす
    step = datetime.timedelta(days=1 if count > 0 else -1)
    remaining = abs(count)
    current = day
    while remaining > 0:
        current = current + step
        # 営業日になった回数を数える（基準日は数えない）
        if is_business_day(current):
            remaining -= 1
    return current


# {
#   "責務": {"count_business_days": "start の翌日から end まで（両端を含む）の営業日の数を返す"},
#   "処理": ["両方の日付を確かめる", "start が end より後なら ValueError にする", "start の翌日から end まで 1 日ずつ進む", "営業日なら数を 1 増やす", "数を返す"],
#   "引数": {"start": "開始日（datetime.date のみ。この日自体は数えない）", "end": "終了日（datetime.date のみ。この日を含む）"},
#   "戻り値": {"count": "営業日の数（int）。start と end が同じ日なら 0"},
#   "エラー": {"TypeError": "start または end が datetime.date でない、または datetime.datetime である", "ValueError": "start が end より後、または年が 2003〜2099 年の範囲外"},
#   "補足": ["add_business_days(start, n) の結果を end にすると、この関数の値は n になる（n が 0 以上の場合）"]
# }
def count_business_days(start, end) -> int:
    first = _require_date(start)
    last = _require_date(end)
    # 両端の年が範囲内かを確かめる
    _check_year_range(first)
    _check_year_range(last)
    if first > last:
        raise ValueError("start は end 以前の日付で指定してください")
    count = 0
    # 開始日は数えないので、翌日から数える
    current = first + datetime.timedelta(days=1)
    while current <= last:
        if is_business_day(current):
            count += 1
        current = current + datetime.timedelta(days=1)
    return count
