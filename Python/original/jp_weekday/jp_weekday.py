"""日付の曜日の日本語表記と、土曜・日曜の判定（標準ライブラリの datetime のみ）。

入力は datetime.date とする。datetime.datetime は日付部分（.date()）だけを使う。
曜日は isoweekday（月=1 … 日=7）で判定し、日曜は 7 として扱う。祝日は判定しない。
"""

import datetime

# 曜日の名前（isoweekday % 7 の添字で引く。添字 0 が日曜、1 が月曜、…、6 が土曜）
_NAMES = ("日", "月", "火", "水", "木", "金", "土")


# {
#   "責務": {"_to_date": "入力を datetime.date に揃え、型が違えば TypeError を送出する"},
#   "処理": ["datetime.datetime なら .date() で日付部分を取り出す", "date でなければ TypeError を送出する", "date を返す"],
#   "引数": {"day": "確かめる日付（datetime.date または datetime.datetime）"},
#   "戻り値": {"result": "日付部分の datetime.date"},
#   "エラー": {"TypeError": "date でも datetime でもない"},
#   "補足": ["datetime.datetime は date の子クラスなので、先に datetime を判定して日付部分を取り出す"]
# }
def _to_date(day) -> datetime.date:
    # datetime.datetime は時刻を含むため、日付部分だけを使う
    if isinstance(day, datetime.datetime):
        return day.date()
    # 日付として扱えない型は受け付けない
    if not isinstance(day, datetime.date):
        raise TypeError("day は datetime.date である必要があります")
    return day


# {
#   "責務": {"weekday_ja": "日付の曜日を日本語の一文字（long=True なら「曜日」付き）で返す"},
#   "処理": ["_to_date で日付部分を得る", "long が bool でなければ TypeError を送出する", "isoweekday % 7 の添字で名前を引く", "long=True なら「曜日」を付けて返す"],
#   "引数": {
#     "day": "曜日を求める日付（datetime.date。datetime.datetime は日付部分を使う）",
#     "long": "True なら「月曜日」のように「曜日」を付ける。省略時は False（「月」）"
#   },
#   "戻り値": {"result": "曜日の日本語表記（例: 「日」「日曜日」）"},
#   "エラー": {
#     "TypeError": "day が date・datetime でない、または long が bool でない"
#   },
#   "補足": ["日曜は isoweekday が 7 なので、7 % 7 = 0 の添字（「日」）になる", "2026-12-20 は日曜で、「日」または「日曜日」を返す"]
# }
def weekday_ja(day, long=False) -> str:
    # 日付部分を取り出す（型が違えばここで TypeError になる）
    d = _to_date(day)
    # long は bool のみ受け付ける（int の 0・1 は通さない）
    if not isinstance(long, bool):
        raise TypeError("long は bool である必要があります")
    # 月=1 … 日=7 を 7 で割った余りで、「日」（0）から「土」（6）の添字にする
    name = _NAMES[d.isoweekday() % 7]
    # 長い形式では「曜日」を付ける
    if long:
        return name + "曜日"
    return name


# {
#   "責務": {"is_weekend": "日付が土曜日か日曜日かを判定する"},
#   "処理": ["_to_date で日付部分を得る", "isoweekday が 6（土）または 7（日）なら True とする"],
#   "引数": {"day": "判定する日付（datetime.date。datetime.datetime は日付部分を使う）"},
#   "戻り値": {"result": "土曜または日曜なら True、平日なら False"},
#   "エラー": {"TypeError": "day が date・datetime でない"},
#   "補足": ["祝日は判定しない。祝日の判定は jp_holiday を使う"]
# }
def is_weekend(day) -> bool:
    # 日付部分を取り出す（型が違えばここで TypeError になる）
    d = _to_date(day)
    # 土曜（6）または日曜（7）かどうか
    return d.isoweekday() in (6, 7)
