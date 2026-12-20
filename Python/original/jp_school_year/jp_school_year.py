"""学年（4 月 2 日始まり）と学齢を、生年月日と基準日から求める（標準ライブラリの datetime のみ）。

学年の区切りは 4 月 2 日で、4 月 2 日〜翌年 4 月 1 日生まれが同じ学年になる。
日付は datetime.date で受け取り、datetime.datetime は日付部分だけを使う。
月日の比較は (月, 日) の整数の組で行う。うるう年の 2 月 29 日は 2 月の生まれとして扱う。
"""

import datetime

# 学年の区切りの（月, 日）。この日から新しい年度（学年）が始まる
_GRADE_BOUNDARY = (4, 2)


# {
#   "責務": {"_as_date": "生年月日または基準日を datetime.date に揃え、型を確かめる"},
#   "処理": ["datetime.datetime なら日付部分だけを取り出す", "date でなければ TypeError を送出する", "date を返す"],
#   "引数": {
#     "value": "確かめる生年月日または基準日",
#     "name": "エラーメッセージに使う引数名（birth または on）"
#   },
#   "戻り値": {"result": "datetime.date の値"},
#   "エラー": {"TypeError": "date でも datetime でもない（文字列を含む）"},
#   "補足": ["datetime は date の子クラスなので、先に datetime を判定して日付部分だけを使う"]
# }
def _as_date(value, name: str) -> datetime.date:
    # datetime は date の子クラスなので、先に判定して日付部分だけを取り出す
    if isinstance(value, datetime.datetime):
        return value.date()
    # 日付でない値（文字列など）は受け付けない
    if not isinstance(value, datetime.date):
        raise TypeError(f"{name} は datetime.date である必要があります")
    return value


# {
#   "責務": {"_prepare": "生年月日と基準日を date に揃え、基準日が生年月日より前でないことを確かめる"},
#   "処理": ["両方を _as_date で date に揃える", "基準日が生年月日より前なら ValueError を送出する", "揃えた生年月日と基準日を返す"],
#   "引数": {
#     "birth": "生年月日（date または datetime）",
#     "on": "基準日（date または datetime）"
#   },
#   "戻り値": {"result": "（生年月日, 基準日）の date の組"},
#   "エラー": {
#     "TypeError": "date でも datetime でもない値が渡された",
#     "ValueError": "基準日が生年月日より前"
#   },
#   "補足": ["生年月日と同じ日の基準日は有効（生まれた日がそのまま基準日になる場合）"]
# }
def _prepare(birth, on) -> tuple:
    # 両方の引数を date に揃える（型の誤りは TypeError になる）
    birth_date = _as_date(birth, "birth")
    on_date = _as_date(on, "on")
    # 基準日が生年月日より前は、年齢や学年を求められない
    if on_date < birth_date:
        raise ValueError("on は birth より前にできません")
    return birth_date, on_date


# {
#   "責務": {"_fiscal_year": "基準日が属する年度（学年の始まりの年）を求める"},
#   "処理": ["基準日の（月, 日）を求める", "4 月 2 日以降なら基準日の年を返す", "4 月 1 日以前なら前年を返す"],
#   "引数": {"on": "基準日（datetime.date）"},
#   "戻り値": {"result": "年度の年（例: 2007 年 4 月 2 日〜2008 年 4 月 1 日は 2007）"},
#   "補足": ["4 月 1 日は前年度に属する", "月日の比較は整数の組で行う"]
# }
def _fiscal_year(on: datetime.date) -> int:
    # 4 月 2 日以降は、その年から始まる年度に属する
    if (on.month, on.day) >= _GRADE_BOUNDARY:
        return on.year
    # 1 月 1 日〜4 月 1 日は、前年から始まる年度に属する
    return on.year - 1


# {
#   "責務": {"_entry_year": "生年月日の属する学年が 1 年生になる年度（学年の始まりの年）を求める"},
#   "処理": ["生年月日の（月, 日）を求める", "4 月 2 日以降の生まれなら、生まれた年に 6 を足す", "4 月 1 日以前の生まれなら、生まれた年に 5 を足す"],
#   "引数": {"birth": "生年月日（datetime.date）"},
#   "戻り値": {"result": "1 年生になる年度の年（学年の始まりの年）"},
#   "補足": [
#     "4 月 2 日生まれは、その年度の 4 月 2 日に満 6 歳になる（例: 2001 年 4 月 2 日生まれは 2007 年度）",
#     "4 月 1 日生まれは、前の学年に属する（例: 2001 年 4 月 1 日生まれは 2006 年度）",
#     "2 月 29 日は 2 月の生まれとして扱う（月日の整数の比較で、うるう年の補正をしない）"
#   ]
# }
def _entry_year(birth: datetime.date) -> int:
    # 4 月 2 日以降の生まれは、生まれた年から 6 年後の年度から 1 年生になる
    if (birth.month, birth.day) >= _GRADE_BOUNDARY:
        return birth.year + 6
    # 4 月 1 日以前の生まれは、生まれた年から 5 年後の年度から 1 年生になる
    return birth.year + 5


# {
#   "責務": {"school_grade": "生年月日と基準日から、基準日時点の学年を求める（小学 1 年を 1、未就学は 0 以下）"},
#   "処理": [
#     "生年月日と基準日を date に揃え、基準日が前なら ValueError を送出する",
#     "基準日が属する年度を求める（4 月 1 日までは前年度）",
#     "生年月日の属する学年が 1 年生になる年度を求める",
#     "年度の差に 1 を足して学年とする"
#   ],
#   "引数": {
#     "birth": "生年月日（datetime.date。datetime.datetime は日付部分だけを使う）",
#     "on": "基準日（datetime.date。datetime.datetime は日付部分だけを使う）"
#   },
#   "戻り値": {"result": "基準日時点の学年の整数（1 が小学 1 年、0 以下は未就学）"},
#   "エラー": {
#     "TypeError": "birth または on が date・datetime でない（文字列を含む）",
#     "ValueError": "on が birth より前"
#   },
#   "補足": [
#     "学年は 4 月 2 日〜翌年 4 月 1 日生まれが同じ学年になる",
#     "基準日が 4 月 2 日になると学年が 1 つ増える",
#     "計算は月と日の整数の比較で行う"
#   ]
# }
def school_grade(birth, on) -> int:
    # 引数を date に揃え、基準日が生年月日より前でないか確かめる
    birth_date, on_date = _prepare(birth, on)
    # 基準日が属する年度と、生年月日の学年の 1 年生の年度を求める
    fiscal_year = _fiscal_year(on_date)
    entry_year = _entry_year(birth_date)
    # 年度の差に 1 を足すと学年になる（同じ年度に 1 年生なら 1）
    return fiscal_year - entry_year + 1


# {
#   "責務": {"school_stage": "学年から学校区分（未就学・小学校・中学校・高等学校・大学等）の名前を求める"},
#   "処理": [
#     "grade が int（bool を除く）か確かめ、違えば TypeError を送出する",
#     "0 以下なら未就学を返す",
#     "1〜6 なら小学校、7〜9 なら中学校、10〜12 なら高等学校を返す",
#     "13 以上なら大学等を返す"
#   ],
#   "引数": {"grade": "school_grade が返す学年の整数"},
#   "戻り値": {"result": "学校区分の名前（未就学・小学校・中学校・高等学校・大学等のいずれか）"},
#   "エラー": {"TypeError": "int でない（文字列・小数・None・bool を含む）"},
#   "補足": ["bool は int の一種だが、学年としては受け付けない"]
# }
def school_stage(grade) -> str:
    # bool は int の一種だが、学年としては受け付けない
    if isinstance(grade, bool) or not isinstance(grade, int):
        raise TypeError("grade は整数（int）である必要があります")
    # 0 以下は小学校に入る前（幼稚園・保育園など）
    if grade <= 0:
        return "未就学"
    # 小学 1 年〜6 年
    if grade <= 6:
        return "小学校"
    # 中学 1 年〜3 年
    if grade <= 9:
        return "中学校"
    # 高校 1 年〜3 年
    if grade <= 12:
        return "高等学校"
    # 13 以上は大学等
    return "大学等"


# {
#   "責務": {"school_age": "生年月日と基準日から、基準日の年度の 4 月 1 日時点の満年齢（学齢）を求める"},
#   "処理": [
#     "生年月日と基準日を date に揃え、基準日が前なら ValueError を送出する",
#     "基準日が属する年度の終わりの 4 月 1 日（翌年の 4 月 1 日）を求める",
#     "4 月 1 日の年から生まれた年を引く",
#     "生まれの月日が 4 月 1 日より後なら、まだ誕生日が来ていないので 1 を引く"
#   ],
#   "引数": {
#     "birth": "生年月日（datetime.date。datetime.datetime は日付部分だけを使う）",
#     "on": "基準日（datetime.date。datetime.datetime は日付部分だけを使う）"
#   },
#   "戻り値": {"result": "4 月 1 日時点の満年齢の整数（学齢）"},
#   "エラー": {
#     "TypeError": "birth または on が date・datetime でない（文字列を含む）",
#     "ValueError": "on が birth より前"
#   },
#   "補足": [
#     "基準日の 4 月 1 日は前年度に属するため、その年度の終わりの 4 月 1 日を基準にする",
#     "小学 1 年の学齢は 6 になる（school_grade の学年と school_age の学齢は、学年 + 5 の関係）",
#     "計算は月と日の整数の比較で行う"
#   ]
# }
def school_age(birth, on) -> int:
    # 引数を date に揃え、基準日が生年月日より前でないか確かめる
    birth_date, on_date = _prepare(birth, on)
    # 基準日の年度が終わる 4 月 1 日（翌年の 4 月 1 日）を基準にする
    reference = datetime.date(_fiscal_year(on_date) + 1, 4, 1)
    # 基準日の年から生まれた年を引く
    age = reference.year - birth_date.year
    # 生まれの月日が 4 月 1 日より後なら、基準の日より誕生日が後なので 1 を引く
    if (birth_date.month, birth_date.day) > (reference.month, reference.day):
        age -= 1
    return age
