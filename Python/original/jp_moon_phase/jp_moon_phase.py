"""月齢の近似計算と月相名の判定（標準ライブラリの datetime のみ）。

日付は UTC の正午とみなし、基準の新月 2000-01-06 からの経過日数を朔望周期で割った余りを月齢とする。
天文計算の精度は求めない。日の出・月の出は扱わない。
"""

import datetime

# 朔望周期（日）。新月から次の新月までの平均的な長さ
_SYNODIC_PERIOD = 29.530588853

# 基準の新月の日付（UTC の正午とみなす）
_EPOCH = datetime.date(2000, 1, 6)

# 月齢として受け付ける上限（この値未満だけを受け付ける）
_AGE_LIMIT = 29.6

# 月相名の区間の境目（中間の値）。新月 0・上弦 7.4・満月 14.8・下弦 22.1 の中間で分ける
_BOUNDARY_NEW_TO_FIRST = 3.7
_BOUNDARY_FIRST_TO_FULL = 11.1
_BOUNDARY_FULL_TO_LAST = 18.45
# 下弦から次の新月（朔望周期の 29.530588853）までの中間
_BOUNDARY_LAST_TO_NEW = (22.1 + _SYNODIC_PERIOD) / 2


# {
#   "責務": {"moon_age": "日付の月齢（新月からの経過日数の近似）を求める"},
#   "処理": [
#     "datetime.datetime や datetime.date 以外の値なら TypeError を送出する",
#     "基準の新月 2000-01-06 からの経過日数（負もあり）を求める",
#     "経過日数を朔望周期で割った余りを 0 以上の float にする"
#   ],
#   "引数": {"date": "月齢を求める日付（datetime.date。UTC の正午とみなす）"},
#   "戻り値": {"result": "月齢（0 以上 29.530588853 未満の float）"},
#   "エラー": {"TypeError": "date が datetime.date でない（datetime.datetime・str を含む）"},
#   "補足": [
#     "基準日より前の日付も、負の経過日数を正に直して範囲内の値を返す",
#     "例: moon_age(date(2000, 1, 6)) は 0.0 になる"
#   ]
# }
def moon_age(date) -> float:
    # datetime.datetime は datetime.date の子クラスなので、先に弾く
    if isinstance(date, datetime.datetime) or not isinstance(date, datetime.date):
        raise TypeError("date は datetime.date である必要があります")
    # 日付は UTC の正午とみなすので、差は整数の日数になる
    elapsed_days = (date - _EPOCH).days
    # Python の % は除数と同じ符号の値を返すため、基準より前でも 0 以上になる
    return float(elapsed_days % _SYNODIC_PERIOD)


# {
#   "責務": {"moon_phase_name": "月齢から大まかな月相名（新月・上弦・満月・下弦）を求める"},
#   "処理": [
#     "bool を除く int・float 以外なら TypeError を送出する",
#     "0 以上 29.6 未満の範囲外（NaN を含む）なら ValueError を送出する",
#     "月齢を区間の境目と比べて月相名を選ぶ"
#   ],
#   "引数": {"age": "月齢（0 以上 29.6 未満の数値）"},
#   "戻り値": {"result": "月相名（新月・上弦・満月・下弦のいずれか）"},
#   "エラー": {
#     "TypeError": "age が int・float でない（bool・str・None を含む）",
#     "ValueError": "age が 0 未満または 29.6 以上"
#   },
#   "補足": [
#     "区間は [0, 3.7)・25.815… 以上を新月、[3.7, 11.1) を上弦、[11.1, 18.45) を満月、[18.45, 25.815…) を下弦とする",
#     "三日月など、設計書にない区間は作らない"
#   ]
# }
def moon_phase_name(age) -> str:
    # bool は int の一種だが、月齢としては受け付けない
    if isinstance(age, bool) or not isinstance(age, (int, float)):
        raise TypeError("age は数値（int または float）である必要があります")
    # 範囲外は受け付けない（NaN も比較が偽になるので、ここで ValueError になる）
    if not (0 <= age < _AGE_LIMIT):
        raise ValueError("age は 0 以上 29.6 未満である必要があります")
    # 新月の区間（0 付近）
    if age < _BOUNDARY_NEW_TO_FIRST:
        return "新月"
    # 上弦の区間（約 7.4 付近）
    if age < _BOUNDARY_FIRST_TO_FULL:
        return "上弦"
    # 満月の区間（約 14.8 付近）
    if age < _BOUNDARY_FULL_TO_LAST:
        return "満月"
    # 下弦の区間（約 22.1 付近）
    if age < _BOUNDARY_LAST_TO_NEW:
        return "下弦"
    # 次の新月に近い区間は新月として扱う
    return "新月"
