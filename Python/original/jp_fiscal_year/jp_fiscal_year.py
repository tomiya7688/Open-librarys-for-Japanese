"""日本の会計年度（4 月始まり）と年度の四半期を求める（標準ライブラリの datetime のみ）。

年度は開始年で表す。4 月 1 日から翌年 3 月 31 日までを 1 年度とする。
入力は datetime.date とし、datetime.datetime は日付部分だけを使う。
"""

from __future__ import annotations

import datetime

# 年度として受け付ける年の下限と上限（両端を含む）
_MIN_YEAR = 1900
_MAX_YEAR = 2099


# {
#   "責務": {"_to_date": "入力を日付（datetime.date）に揃える"},
#   "処理": ["datetime.datetime なら日付部分だけを取り出す", "datetime.date ならそのまま返す", "それ以外は TypeError を送出する"],
#   "引数": {"value": "変換する値（datetime.date または datetime.datetime を想定）"},
#   "戻り値": {"result": "日付部分の datetime.date"},
#   "エラー": {"TypeError": "datetime.date でも datetime.datetime でもない（文字列を含む）"},
#   "補足": ["datetime.datetime は datetime.date の下位型なので、先に datetime 側を判定する"]
# }
def _to_date(value) -> datetime.date:
    # datetime.datetime は時刻を捨てて日付部分だけを使う
    if isinstance(value, datetime.datetime):
        return value.date()
    # 日付はそのまま使う
    if isinstance(value, datetime.date):
        return value
    # 文字列などは受け付けない
    raise TypeError("date は datetime.date である必要があります")


# {
#   "責務": {"_require_year": "年度が 1900 から 2099 の int（bool を除く）であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "範囲外なら ValueError を送出する"],
#   "引数": {"year": "確かめる年度（開始年）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1900 から 2099 の範囲外"},
#   "補足": ["bool は int の一種だが、年度としては受け付けない"]
# }
def _require_year(year) -> None:
    # bool は int の一種だが、年度としては受け付けない
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError("year は整数（int）である必要があります")
    # 年度は 1900 年から 2099 年の範囲に限る
    if year < _MIN_YEAR or year > _MAX_YEAR:
        raise ValueError("year は 1900 以上 2099 以下である必要があります")


# {
#   "責務": {"fiscal_year": "日付が属する年度（開始年）を求める"},
#   "処理": ["入力を日付に揃える", "4 月以降なら同じ年、1 月から 3 月なら前年とする", "結果が 1900 から 2099 の範囲外なら ValueError を送出する"],
#   "引数": {"date": "年度を求める日付（datetime.date。datetime.datetime は日付部分だけ使う）"},
#   "戻り値": {"result": "年度（開始年）の整数。例: 2026 年 3 月 31 日は 2025"},
#   "エラー": {
#     "TypeError": "datetime.date でも datetime.datetime でもない（文字列を含む）",
#     "ValueError": "求めた年度が 1900 から 2099 の範囲外"
#   },
#   "補足": ["年度は開始年で表す。2026 年 3 月 31 日は 2025 年度、2026 年 4 月 1 日は 2026 年度", "範囲は入力の年ではなく、求めた年度の値で判定する"]
# }
def fiscal_year(date) -> int:
    # 入力を日付に揃える（datetime なら日付部分だけ）
    d = _to_date(date)
    # 4 月以降は同じ年、1 月から 3 月は前の年が年度になる
    year = d.year if d.month >= 4 else d.year - 1
    # 求めた年度が受け付ける範囲に入っているか確かめる
    if year < _MIN_YEAR or year > _MAX_YEAR:
        raise ValueError("年度は 1900 以上 2099 以下である必要があります")
    return year


# {
#   "責務": {"fiscal_range": "年度の開始日（4/1）と終了日（翌年 3/31）を求める"},
#   "処理": ["year が 1900 から 2099 の int（bool を除く）か確かめる", "year 年 4 月 1 日を開始日とする", "year + 1 年 3 月 31 日を終了日とする"],
#   "引数": {"year": "年度（開始年）。1900 から 2099 の整数"},
#   "戻り値": {"result": "(開始日, 終了日) の tuple。どちらも datetime.date"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1900 から 2099 の範囲外"},
#   "補足": ["例: fiscal_range(2026) は (2026-04-01, 2027-03-31)", "うるう年の 2 月 29 日は、その 2 月が属する年度に含まれる"]
# }
def fiscal_range(year) -> tuple[datetime.date, datetime.date]:
    # 年度の値を先に検査する
    _require_year(year)
    # 年度の開始日は year 年の 4 月 1 日
    start = datetime.date(year, 4, 1)
    # 年度の終了日は翌年の 3 月 31 日
    end = datetime.date(year + 1, 3, 31)
    return (start, end)


# {
#   "責務": {"fiscal_quarter": "日付が年度の第何四半期かを求める"},
#   "処理": ["入力を日付に揃える", "4 から 6 月なら 1、7 から 9 月なら 2、10 から 12 月なら 3、1 から 3 月なら 4 とする"],
#   "引数": {"date": "四半期を求める日付（datetime.date。datetime.datetime は日付部分だけ使う）"},
#   "戻り値": {"result": "年度内の四半期（1 から 4 の整数）"},
#   "エラー": {"TypeError": "datetime.date でも datetime.datetime でもない（文字列を含む）"},
#   "補足": ["四半期は月だけで決まり、年度の範囲（1900 から 2099）による ValueError は出さない"]
# }
def fiscal_quarter(date) -> int:
    # 入力を日付に揃える（datetime なら日付部分だけ）
    d = _to_date(date)
    # 月から四半期を決める（4 月始まり）
    if d.month >= 10:
        return 3
    if d.month >= 7:
        return 2
    if d.month >= 4:
        return 1
    return 4


# {
#   "責務": {"fiscal_label": "日付の年度を「2026年度」の形式の文字列にする"},
#   "処理": ["fiscal_year で年度（開始年）を求める", "年度の後ろに「年度」を付けて文字列にする"],
#   "引数": {"date": "表記を求める日付（datetime.date。datetime.datetime は日付部分だけ使う）"},
#   "戻り値": {"result": "「2026年度」の形式の文字列"},
#   "エラー": {
#     "TypeError": "datetime.date でも datetime.datetime でもない（文字列を含む）",
#     "ValueError": "求めた年度が 1900 から 2099 の範囲外"
#   },
#   "補足": ["例: fiscal_label(date(2026, 3, 31)) は \"2025年度\""]
# }
def fiscal_label(date) -> str:
    # 年度（開始年）を求める。範囲外や型の誤りはここで例外になる
    year = fiscal_year(date)
    # 「年度」を付けて表記にする
    return f"{year}年度"
