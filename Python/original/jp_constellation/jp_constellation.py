"""誕生日（月と日）から西洋占星術の太陽星座（12 星座）を求める（標準ライブラリの dataclasses と datetime のみ）。

星座の区切りは、年をまたがない「月日」の表で決める。
区切りの日は、その日から新しい星座になる。
2 月 29 日は、うるう年の有無に関係なく魚座として扱う。
"""

import dataclasses
import datetime

# {
#   "責務": {"Constellation": "1 つの星座の日本語名・英語名・開始の月日を保持する不変のデータ"},
#   "フィールド": {
#     "name": "星座の日本語名（例: 牡羊座）",
#     "english": "星座の英語名（例: Aries）",
#     "start": "星座の開始の (月, 日)。その日から新しい星座になる"
#   },
#   "処理": ["生成後は値を変更できないように frozen で定義する"],
#   "補足": ["等値比較は 3 つのフィールドがすべて同じかどうかで行われる"]
# }
@dataclasses.dataclass(frozen=True)
class Constellation:
    # 星座の日本語名
    name: str
    # 星座の英語名
    english: str
    # 星座の開始の (月, 日)
    start: tuple[int, int]


# 12 星座の区切りの表（設計書の順。牡羊座から始まる）
_TABLE = (
    Constellation("牡羊座", "Aries", (3, 21)),
    Constellation("牡牛座", "Taurus", (4, 20)),
    Constellation("双子座", "Gemini", (5, 21)),
    Constellation("蟹座", "Cancer", (6, 22)),
    Constellation("獅子座", "Leo", (7, 23)),
    Constellation("乙女座", "Virgo", (8, 23)),
    Constellation("天秤座", "Libra", (9, 23)),
    Constellation("蠍座", "Scorpio", (10, 23)),
    Constellation("射手座", "Sagittarius", (11, 22)),
    Constellation("山羊座", "Capricorn", (12, 22)),
    Constellation("水瓶座", "Aquarius", (1, 20)),
    Constellation("魚座", "Pisces", (2, 19)),
)


# {
#   "責務": {"_require_month_day": "月と日が整数で、かつ存在する月日であることを確かめる"},
#   "処理": [
#     "月か日が bool なら TypeError を送出する",
#     "月か日が int でなければ TypeError を送出する",
#     "月が 1〜12 でなければ ValueError を送出する",
#     "日が 1〜31 でなければ ValueError を送出する",
#     "うるう年を含む年 2000 の暦で存在しない日付（2/30 など）なら ValueError を送出する"
#   ],
#   "引数": {
#     "month": "確かめる月",
#     "day": "確かめる日"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "月または日が bool または int でない",
#     "ValueError": "月が 1〜12 でない、日が 1〜31 でない、または存在しない日付"
#   },
#   "補足": ["年は 2000 を使い、うるう年の 2/29 を存在する日付として通す"]
# }
def _require_month_day(month, day) -> None:
    # bool は int の一種だが、月日としては受け付けない
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError("month は整数（int）である必要があります")
    if isinstance(day, bool) or not isinstance(day, int):
        raise TypeError("day は整数（int）である必要があります")
    # 月は 1 から 12 の範囲に限る
    if month < 1 or month > 12:
        raise ValueError("month は 1 以上 12 以下である必要があります")
    # 日は 1 から 31 の範囲に限る
    if day < 1 or day > 31:
        raise ValueError("day は 1 以上 31 以下である必要があります")
    # 2/30 などの存在しない日付は、暦の計算で ValueError になる
    datetime.date(2000, month, day)


# {
#   "責務": {"constellation": "月と日から、その日の太陽星座を返す"},
#   "処理": [
#     "month と day を検査する",
#     "月日を 月×100+日 の整数の値にして比べやすくする",
#     "区切りの表から、開始の月日が対象の日以下で最も新しい星座を選ぶ",
#     "どの区切りより前（1 月 19 日以前）の日は、表の中で最も後の山羊座を選ぶ"
#   ],
#   "引数": {
#     "month": "月（1〜12）",
#     "day": "日（1〜31。存在する日付であること）"
#   },
#   "戻り値": {"result": "その月日の星座（Constellation）"},
#   "エラー": {
#     "TypeError": "month または day が bool または int でない",
#     "ValueError": "月が 1〜12 でない、日が 1〜31 でない、または存在しない日付"
#   },
#   "補足": [
#     "区切りの日は、その日から新しい星座になる（例: 3/21 は牡羊座）",
#     "2/29 は魚座になる",
#     "戻り値は内部の表の要素をそのまま返す（不変のため共有しても安全）"
#   ]
# }
def constellation(month: int, day: int) -> Constellation:
    # 型と範囲と存在する日付を確かめる
    _require_month_day(month, day)
    # 月日を 月×100+日 にして、整数の大小で区切りを比べる
    target = month * 100 + day
    # 対象の日以下の開始で最も新しいものを探す（区切りの日を含む）
    best = None
    best_key = -1
    latest = None
    latest_key = -1
    for item in _TABLE:
        key = item.start[0] * 100 + item.start[1]
        # 表の中で最も後の開始（1 月 1 日から 1 月 19 日は、ここで山羊座になる）
        if key > latest_key:
            latest = item
            latest_key = key
        # 対象の日以下で最も新しい開始を選ぶ
        if key <= target and key > best_key:
            best = item
            best_key = key
    # どの区切りより前なら、前年から続く最後の星座（山羊座）を返す
    if best is None:
        return latest
    return best


# {
#   "責務": {"constellation_of": "datetime.date（または datetime.datetime）の月と日から星座を返す"},
#   "処理": [
#     "date が datetime.date のインスタンスか確かめる",
#     "date の月と日を constellation に渡す"
#   ],
#   "引数": {"date": "星座を求める日付（datetime.date。datetime.datetime も可）"},
#   "戻り値": {"result": "その日付の星座（Constellation）"},
#   "エラー": {"TypeError": "date が datetime.date でない"},
#   "補足": [
#     "datetime.datetime は datetime.date の一種なので、時刻を無視して日付部分だけを使う",
#     "年は使わない（年によらず月日だけで星座が決まる）"
#   ]
# }
def constellation_of(date: datetime.date) -> Constellation:
    # datetime.date（datetime.datetime を含む）以外は受け付けない
    if not isinstance(date, datetime.date):
        raise TypeError("date は datetime.date である必要があります")
    # 年は見ず、月と日だけで星座を決める
    return constellation(date.month, date.day)


# {
#   "責務": {"all_constellations": "12 星座を区切りの順（牡羊座から）のリストで返す"},
#   "処理": ["内部の表から新しいリストを作って返す"],
#   "戻り値": {"result": "12 件の Constellation のリスト（表の順）"},
#   "補足": [
#     "毎回新しいリストを返すため、呼び出し側でリストを変更しても内部の表には影響しない",
#     "要素の Constellation は不変である"
#   ]
# }
def all_constellations() -> list[Constellation]:
    # 表の内容を新しいリストに詰めて返す
    return list(_TABLE)
