"""月の和風の呼び名（睦月・如月など）と季節の求め方（標準ライブラリのみ）。

月は 1〜12 の int で扱い、和風の呼び名は 1 睦月から 12 師走までの対応表で変換する。
季節の区切りは気象庁の区分（3〜5 月が春、6〜8 月が夏、9〜11 月が秋、12〜2 月が冬）に従う。
"""

# 月（1〜12）から和風の呼び名への対応表
_MONTH_NAMES = {
    1: "睦月",
    2: "如月",
    3: "弥生",
    4: "卯月",
    5: "皐月",
    6: "水無月",
    7: "文月",
    8: "葉月",
    9: "長月",
    10: "神無月",
    11: "霜月",
    12: "師走",
}

# 和風の呼び名から月への逆引き表（_MONTH_NAMES の逆）
_NAME_TO_MONTH = {name: month for month, name in _MONTH_NAMES.items()}

# 月から季節への対応（気象庁の区分）
_SEASONS = {
    3: "春", 4: "春", 5: "春",
    6: "夏", 7: "夏", 8: "夏",
    9: "秋", 10: "秋", 11: "秋",
    12: "冬", 1: "冬", 2: "冬",
}


# {
#   "責務": {"_require_month": "月が 1〜12 の int（bool を除く）であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "1〜12 の範囲外なら ValueError を送出する"],
#   "引数": {"month": "確かめる月（数字）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1 から 12 の範囲外"},
#   "補足": ["公開関数の先頭で呼び、不正な値を早く知らせる"]
# }
def _require_month(month) -> None:
    # bool は int の一種だが、月としては受け付けない
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError("month は整数（int）である必要があります")
    # 月は 1 月から 12 月の範囲に限る
    if month < 1 or month > 12:
        raise ValueError("month は 1 以上 12 以下である必要があります")


# {
#   "責務": {"month_name_ja": "月（1〜12）の和風の呼び名を返す"},
#   "処理": ["month が bool・int 以外なら TypeError を送出する", "1〜12 の範囲外なら ValueError を送出する", "対応表から呼び名を取り出して返す"],
#   "引数": {"month": "月（1〜12 の int）"},
#   "戻り値": {"name": "和風の呼び名（例: 1 は睦月、12 は師走）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1 から 12 の範囲外"},
#   "補足": ["日本語の別名は 和風月名 である（日本語.py）"]
# }
def month_name_ja(month: int) -> str:
    # 引数を検査する
    _require_month(month)
    # 対応表から和風の呼び名を返す
    return _MONTH_NAMES[month]


# {
#   "責務": {"month_from_name": "和風の呼び名から月（1〜12）を返す"},
#   "処理": ["name が str でなければ TypeError を送出する", "呼び名との完全一致を逆引き表で探す", "見つからなければ ValueError を送出する", "見つかった月を返す"],
#   "引数": {"name": "和風の呼び名（例: 睦月、師走）"},
#   "戻り値": {"month": "月（1〜12 の int）"},
#   "エラー": {"TypeError": "str でない", "ValueError": "対応表の呼び名と完全一致しない（異体字・前後の空白も含む）"},
#   "補足": ["前後の空白の除去や異体字の読み替えはしない", "日本語の別名は 月名解析 である（日本語.py）"]
# }
def month_from_name(name: str) -> int:
    # str でなければ受け付けない
    if not isinstance(name, str):
        raise TypeError("name は文字列（str）である必要があります")
    # 完全一致だけを探す（空白の除去や異体字の読み替えはしない）
    if name not in _NAME_TO_MONTH:
        raise ValueError("name は睦月〜師走のいずれかの完全一致である必要があります")
    # 対応する月を返す
    return _NAME_TO_MONTH[name]


# {
#   "責務": {"season_of": "月（1〜12）から季節（春・夏・秋・冬）を返す"},
#   "処理": ["month が bool・int 以外なら TypeError を送出する", "1〜12 の範囲外なら ValueError を送出する", "季節の対応表から季節を取り出して返す"],
#   "引数": {"month": "月（1〜12 の int）"},
#   "戻り値": {"season": "季節（春・夏・秋・冬のいずれか）"},
#   "エラー": {"TypeError": "bool または int でない", "ValueError": "1 から 12 の範囲外"},
#   "補足": ["区切りは気象庁の区分（3〜5 月春、6〜8 月夏、9〜11 月秋、12〜2 月冬）", "日本語の別名は 季節 である（日本語.py）"]
# }
def season_of(month: int) -> str:
    # 引数を検査する
    _require_month(month)
    # 季節の対応表から季節を返す
    return _SEASONS[month]
