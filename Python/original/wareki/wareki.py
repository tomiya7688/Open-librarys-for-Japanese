"""西暦と和暦（元号）を相互に変換するライブラリの本体です。

標準ライブラリの datetime と re、unicodedata だけを使います。
設計書: docs/libraries/wareki.md
"""

import datetime
import re
import unicodedata

# 元号の表（開始日の昇順）。各要素は (元号名, 開始日) です。
# 開始日の前日までが前の元号、開始日当日からが新しい元号になります。
ERAS = (
    ("明治", datetime.date(1868, 1, 1)),
    ("大正", datetime.date(1912, 7, 30)),
    ("昭和", datetime.date(1926, 12, 25)),
    ("平成", datetime.date(1989, 1, 8)),
    ("令和", datetime.date(2019, 5, 1)),
)

# 元年の表記（和暦の年が 1 のときに使う文字）
_GANNEN = "元"

# 和暦の文字列を解析する正規表現（元号名・元年または年・月・日）
_WAREKI_PATTERN = re.compile(
    r"^(" + "|".join(name for name, _ in ERAS) + r")"
    r"(元|[0-9]+)年([0-9]+)月([0-9]+)日$"
)


# {"責務":{"_find_era_by_date":"日付が属する元号の名前と開始日を返す"},
#  "処理":["明治より前の日付はエラーにする","開始日の新しい元号から順に、開始日以降の最初の元号を選ぶ"],
#  "引数":{"date":"調べる日付（datetime.date）"},
#  "戻り値":{"era":"(元号名, 開始日) の組"},
#  "エラー":{"ValueError":"明治元年1月1日より前の日付"},
#  "補足":["表に無い将来の日付は、最後の元号（令和）として扱う"]}
def _find_era_by_date(date):
    """Return the (name, start) tuple of the era that contains the date."""
    # 明治より前は表の範囲外なのでエラーにする
    if date < ERAS[0][1]:
        raise ValueError("明治より前の日付は和暦に変換できません: {}".format(date))
    # 新しい元号から順に見て、開始日以降の最初の元号を選ぶ
    for name, start in reversed(ERAS):
        if date >= start:
            return name, start
    # ここには到達しない（上の検査で明治より前は除外済み）
    raise ValueError("元号が見つかりません: {}".format(date))


# {"責務":{"to_wareki":"datetime.date を元号・年・月・日の和暦の文字列にする"},
#  "処理":["日付が属する元号と開始日を求める","元号の年を開始日の年から計算する（1 のときは元年）","「元号名 年 月 日」の文字列を組み立てる"],
#  "引数":{"date":"変換する日付（datetime.date）"},
#  "戻り値":{"wareki":"例: 令和元年5月1日 の形の文字列"},
#  "エラー":{"ValueError":"明治元年1月1日より前の日付"},
#  "補足":["年が 1 のときは「元年」と書く","開始日当日は新しい元号になる"]}
def to_wareki(date):
    """Convert a datetime.date to a Japanese era string such as 令和5年3月1日."""
    # 日付が属する元号を求める
    name, start = _find_era_by_date(date)
    # 元号の年（開始した年を1年目とする）
    year = date.year - start.year + 1
    # 1年目は「元年」と書く
    year_text = _GANNEN if year == 1 else str(year)
    return "{}{}年{}月{}日".format(name, year_text, date.month, date.day)


# {"責務":{"from_wareki":"元号・年・月・日から datetime.date を作る"},
#  "処理":["元号名を表から探す","年を整数にする（「元」は 1 とする）","開始日の年に年の差を足して西暦の年を求める","日付を作り、その元号の範囲に入っているか確かめる"],
#  "引数":{"era":"元号名（例: 令和）","year":"元号の年（整数、または「元」）","month":"月（整数）","day":"日（整数）"},
#  "戻り値":{"date":"変換した西暦の日付（datetime.date）"},
#  "エラー":{"ValueError":"表に無い元号、年が 1 未満、存在しない日付、元号の範囲外の日付"},
#  "補足":["元号の範囲は、開始日から次の元号の開始日の前日まで（令和は上限なし）","平成元年1月7日のように前の元号の範囲に入る日付はエラーになる"]}
def from_wareki(era, year, month, day):
    """Build a datetime.date from an era name, era year, month and day."""
    # 元号名を表から探す（無ければエラー）
    matched = [(i, start) for i, (name, start) in enumerate(ERAS) if name == era]
    if not matched:
        raise ValueError("表に無い元号です: {}".format(era))
    index, start = matched[0]
    # 年を整数にする（「元」は 1 とする）
    if year == _GANNEN:
        era_year = 1
    else:
        era_year = int(year)
    if era_year < 1:
        raise ValueError("元号の年は 1 以上にしてください: {}".format(year))
    # 開始日の年に年の差を足して西暦の年を求める
    gregorian_year = start.year + era_year - 1
    # 存在する日付か確かめる（うるう日などはここでエラーになる）
    result = datetime.date(gregorian_year, int(month), int(day))
    # 元号の範囲（次の元号の開始日の前日まで）に入っているか確かめる
    if index + 1 < len(ERAS):
        end = ERAS[index + 1][1] - datetime.timedelta(days=1)
    else:
        end = datetime.date.max
    if result < start or result > end:
        raise ValueError("{}の範囲外の日付です: {}{}年{}月{}日".format(era, era, year, month, day))
    return result


# {"責務":{"parse_wareki":"「令和5年3月1日」のような和暦の文字列を datetime.date にする"},
#  "処理":["全角数字などを NFKC で半角にする","正規表現で「元号 年 月 日」の形を調べる","from_wareki で西暦の日付にする"],
#  "引数":{"text":"和暦の文字列（例: 令和5年3月1日、平成元年1月8日）"},
#  "戻り値":{"date":"解析した西暦の日付（datetime.date）"},
#  "エラー":{"ValueError":"形式が合わない文字列、または from_wareki と同じエラー"},
#  "補足":["入力の「元」は元年として受け付ける","前後の空白は無視する"]}
def parse_wareki(text):
    """Parse a Japanese era string such as 令和5年3月1日 into a datetime.date."""
    # 全角数字などを半角にそろえる
    normalized = unicodedata.normalize("NFKC", text).strip()
    # 「元号 年 月 日」の形か調べる
    match = _WAREKI_PATTERN.match(normalized)
    if match is None:
        raise ValueError("和暦の形式ではありません: {}".format(text))
    era, year, month, day = match.groups()
    # 西暦の日付にする（範囲外などのエラーはここで出る）
    return from_wareki(era, year, month, day)
