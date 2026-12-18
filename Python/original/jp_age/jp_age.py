"""jp_age: 生年月日と基準日から満年齢・数え年・年齢区分を求める関数（標準ライブラリ datetime のみ）。

設計は docs/libraries/jp-age.md を参照。
"""

import datetime

# 未成年と成人の境目（18 歳未満は未成年）
_ADULT_AGE = 18

# 成人と高齢者の境目（65 歳以上は高齢者）
_SENIOR_AGE = 65


# {
#   "責務": {"_require_date": "引数が datetime.date であり、datetime.datetime ではないことを確かめる"},
#   "処理": ["datetime.datetime であれば TypeError を送出する", "datetime.date でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値", "name": "エラー文に出す引数名"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が datetime.date でない、または datetime.datetime である"},
#   "補足": ["datetime.datetime は datetime.date の下位型のため、先に判定して弾く", "bool は date ではないため自然に弾かれる"]
# }
def _require_date(value, name: str) -> None:
    # datetime.datetime は date の下位型なので、先に弾かないと通ってしまう
    if isinstance(value, datetime.datetime):
        raise TypeError(f"{name} は datetime.date である必要があります（datetime.datetime は不可）")
    # date 以外（文字列・数値・bool など）はすべて弾く
    if not isinstance(value, datetime.date):
        raise TypeError(f"{name} は datetime.date である必要があります")


# {
#   "責務": {"_is_leap_year": "西暦の年が閏年かを判定する"},
#   "処理": ["4 で割り切れるかを見る", "100 で割り切れる年は平年とする", "400 で割り切れる年は閏年とする"],
#   "引数": {"year": "判定する西暦の年"},
#   "戻り値": {"result": "閏年なら True、平年なら False"},
#   "補足": ["グレゴリオ暦の規則に従う"]
# }
def _is_leap_year(year: int) -> bool:
    # 400 で割り切れる年は閏年、100 で割り切れる年は平年、4 で割り切れる年は閏年
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)


# {
#   "責務": {"_birthday_in_year": "指定した年における誕生日の日付を求める"},
#   "処理": ["生まれが 2 月 29 日で、指定年が平年なら 3 月 1 日を返す", "それ以外は同じ月日で指定年の日付を返す"],
#   "引数": {"birth": "生年月日", "year": "誕生日を求める西暦の年"},
#   "戻り値": {"result": "指定年の誕生日（datetime.date）"},
#   "補足": ["2 月 29 日生まれは平年では 3 月 1 日を誕生日とみなす（設計書の規則）"]
# }
def _birthday_in_year(birth: datetime.date, year: int) -> datetime.date:
    # 2 月 29 日生まれで、その年が平年の時だけ 3 月 1 日に読み替える
    if birth.month == 2 and birth.day == 29 and not _is_leap_year(year):
        return datetime.date(year, 3, 1)
    # 通常は同じ月日の日付を返す
    return datetime.date(year, birth.month, birth.day)


# {
#   "責務": {"full_age": "生年月日と基準日から満年齢を求める"},
#   "処理": ["birth と today が datetime.date か確かめる", "today が birth より前なら ValueError を送出する", "基準日の年から生年を引く", "基準日が今年の誕生日より前なら 1 を引く", "満年齢を返す"],
#   "引数": {"birth": "生年月日（datetime.date）", "today": "基準日（datetime.date）"},
#   "戻り値": {"result": "満年齢（0 以上の整数）"},
#   "エラー": {"TypeError": "birth または today が datetime.date でない、または datetime.datetime である", "ValueError": "today が birth より前である"},
#   "補足": ["2 月 29 日生まれは、平年では 3 月 1 日を誕生日とみなす", "基準日当日が誕生日なら、その日から 1 歳加わる"]
# }
def full_age(birth: datetime.date, today: datetime.date) -> int:
    # 型を先に確かめ、不正な入力を早く知らせる
    _require_date(birth, "birth")
    _require_date(today, "today")
    # 基準日が生年月日より前は計算できないため止める
    if today < birth:
        raise ValueError("today は birth より前にできません")
    # 年の差を基本の年齢にする
    years = today.year - birth.year
    # 基準日が今年の誕生日より前なら、まだ誕生日を迎えていないので 1 を引く
    if today < _birthday_in_year(birth, today.year):
        years -= 1
    return years


# {
#   "責務": {"kazoe_age": "生年月日と基準日から数え年を求める"},
#   "処理": ["birth と today が datetime.date か確かめる", "today が birth より前なら ValueError を送出する", "基準日の年から生年を引き、1 を足す", "数え年を返す"],
#   "引数": {"birth": "生年月日（datetime.date）", "today": "基準日（datetime.date）"},
#   "戻り値": {"result": "数え年（1 以上の整数）"},
#   "エラー": {"TypeError": "birth または today が datetime.date でない、または datetime.datetime である", "ValueError": "today が birth より前である"},
#   "補足": ["誕生日に関係なく、生まれた年を 1 歳とする", "満年齢より 1 大きいか、同じになる"]
# }
def kazoe_age(birth: datetime.date, today: datetime.date) -> int:
    # 型を先に確かめ、不正な入力を早く知らせる
    _require_date(birth, "birth")
    _require_date(today, "today")
    # 基準日が生年月日より前は計算できないため止める
    if today < birth:
        raise ValueError("today は birth より前にできません")
    # 生まれた年を 1 歳とするため、年の差に 1 を足す
    return today.year - birth.year + 1


# {
#   "責務": {"age_group": "年齢から年齢区分の文字列を求める"},
#   "処理": ["age が int かを確かめる（bool と小数は不可）", "負の値なら ValueError を送出する", "18 歳未満なら「未成年」を返す", "65 歳未満なら「成人」を返す", "それ以外は「高齢者」を返す"],
#   "引数": {"age": "年齢（0 以上の整数）"},
#   "戻り値": {"result": "「未成年」「成人」「高齢者」のいずれか"},
#   "エラー": {"TypeError": "age が int でない、または bool である", "ValueError": "age が負の値である"},
#   "補足": ["境目は 18 歳以上で成人、65 歳以上で高齢者とする", "満年齢か数え年かは問わず、渡された年齢で区分する"]
# }
def age_group(age: int) -> str:
    # bool は int の下位型なので、先に弾かないと 1 や 0 として通ってしまう
    if isinstance(age, bool) or not isinstance(age, int):
        raise TypeError("age は int（整数）である必要があります")
    # 年齢は 0 以上の整数のみ受け付ける
    if age < 0:
        raise ValueError("age は 0 以上である必要があります")
    # 18 歳未満は未成年
    if age < _ADULT_AGE:
        return "未成年"
    # 65 歳未満は成人
    if age < _SENIOR_AGE:
        return "成人"
    # 65 歳以上は高齢者
    return "高齢者"
