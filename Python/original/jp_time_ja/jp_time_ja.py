"""日本語の時刻表記（「午後3時5分」など）と、24 時間制の時・分の相互変換（標準ライブラリの re のみ）。

時は 0 以上 23 以下の int、分は 0 以上 59 以下の int で扱う。
表記は 12 時間制の「午前」「午後」と「時」「分」を使い、数字は ASCII だけを受け付ける。
"""

import re

# 時刻表記の形式（午前・午後、1〜2 桁の時、「時」、任意で 1〜2 桁の分と「分」）。数字は ASCII の 0〜9 だけ
_PATTERN = re.compile(r"(午前|午後)([0-9]{1,2})時(?:([0-9]{1,2})分)?")

# 「午前」「午後」の表記の後に使う、時の上限（12 時間制の最大）
_MAX_DISPLAY_HOUR = 12

# 分の上限（0 以上 59 以下）
_MAX_MINUTE = 59

# 24 時間制の時の上限（0 以上 23 以下）
_MAX_HOUR = 23


# {
#   "責務": {"_require_int": "値が int（bool を除く）であることと、範囲内であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "範囲外なら ValueError を送出する"],
#   "引数": {
#     "value": "確かめる値",
#     "name": "エラー文に使う引数名（hour または minute）",
#     "upper": "許される最大値（この値以下）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "0 未満、または upper を超える"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_int(value, name: str, upper: int) -> None:
    # bool は int の一種だが、時や分としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は整数（int）である必要があります")
    # 0 未満または上限を超える値は表記できない
    if value < 0 or value > upper:
        raise ValueError(f"{name} は 0 以上 {upper} 以下である必要があります")


# {
#   "責務": {"format_time_ja": "24 時間制の時と分を「午前9時」「午後3時5分」の形の日本語表記にする"},
#   "処理": [
#     "hour と minute の型と範囲を確かめる",
#     "hour が 12 未満なら「午前」、それ以外は「午後」を選ぶ",
#     "表示上の時を hour % 12 で求める（0 のときは 0 と表示する）",
#     "minute が 0 でなければ「分」を付けて 0 埋めせずに続ける"
#   ],
#   "引数": {
#     "hour": "24 時間制の時（0 以上 23 以下の int）",
#     "minute": "分（0 以上 59 以下の int）。省略時は 0"
#   },
#   "戻り値": {"text": "日本語の時刻表記（例: 午後3時5分、午前0時）"},
#   "エラー": {
#     "TypeError": "hour または minute が bool・int 以外",
#     "ValueError": "hour が 0〜23 の範囲外、または minute が 0〜59 の範囲外"
#   },
#   "補足": ["午前0時・午後0時の表記は規則どおり（0 時は午前0時、12 時は午後0時）", "分が 0 のときは「分」を省く"]
# }
def format_time_ja(hour, minute=0) -> str:
    # 引数の型と範囲を先に確かめる
    _require_int(hour, "hour", _MAX_HOUR)
    _require_int(minute, "minute", _MAX_MINUTE)

    # 12 時より前は午前、12 時以降は午後
    period = "午前" if hour < _MAX_DISPLAY_HOUR else "午後"
    # 表示上の時（0 と 12 は 0 と表示する）
    display_hour = hour % _MAX_DISPLAY_HOUR

    text = f"{period}{display_hour}時"
    # 分が 0 のときは「分」を省き、0 以外は 0 埋めせずに付ける
    if minute != 0:
        text += f"{minute}分"
    return text


# {
#   "責務": {"parse_time_ja": "日本語の時刻表記を 24 時間制の (時, 分) に直す"},
#   "処理": [
#     "text が str でなければ TypeError を送出する",
#     "形式（午前・午後、時、任意の分）に合うか調べ、合わなければ ValueError を送出する",
#     "時と分の数字を int にし、範囲（時 0〜12、分 0〜59）を確かめる",
#     "午前は 12 を 0 に、午後は 12 以外に 12 を足して 24 時間制にする",
#     "(時, 分) のタプルを返す"
#   ],
#   "引数": {"text": "日本語の時刻表記（例: 午後3時5分、午前12時）"},
#   "戻り値": {"result": "(hour24, minute) のタプル。hour24 は 0〜23 の int、minute は 0〜59 の int。分が無い場合は 0"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "午前・午後が無い、「時」が無い、数字が不正（全角・英字・範囲外）"
#   },
#   "補足": ["「午前12時」は 0 時、「午後12時」は 12 時として読む", "数字は ASCII の 0〜9 だけを受け付ける"]
# }
def parse_time_ja(text):
    # 型を確かめる
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")

    # 形式全体に合うか調べる（前後の余分な文字も不正とする）
    match = _PATTERN.fullmatch(text)
    if match is None:
        raise ValueError(f"時刻表記の形式が合いません: {text!r}")

    period, hour_text, minute_text = match.group(1), match.group(2), match.group(3)

    # 表示上の時を int にし、0〜12 の範囲を確かめる
    display_hour = int(hour_text)
    if display_hour > _MAX_DISPLAY_HOUR:
        raise ValueError(f"時は 0 以上 12 以下である必要があります: {text!r}")

    # 分が省かれていれば 0 分とする
    minute = 0 if minute_text is None else int(minute_text)
    if minute > _MAX_MINUTE:
        raise ValueError(f"分は 0 以上 59 以下である必要があります: {text!r}")

    # 午前は 12 時を 0 時にし、午後は 12 時以外に 12 を足す
    if period == "午前":
        hour24 = 0 if display_hour == _MAX_DISPLAY_HOUR else display_hour
    else:
        hour24 = display_hour if display_hour == _MAX_DISPLAY_HOUR else display_hour + _MAX_DISPLAY_HOUR

    return (hour24, minute)
