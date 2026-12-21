"""二十四節気の日時を太陽黄経から計算するモジュール。

太陽の位置は Meeus『Astronomical Algorithms』の低精度の式（第25章相当）を自前で実装しています。
精度は日単位の目安で、分単位の正確さは求めません。
"""

import math
from datetime import datetime, timedelta, timezone

# 太陽黄経の計算に使う基準時刻（J2000.0 = 2000-01-01 12:00 UTC）
_J2000 = datetime(2000, 1, 1, 12, 0, 0)

# 二十四節気の度と名前の対応表
_SOLAR_TERM_NAMES = {
    0: "春分",
    15: "清明",
    30: "穀雨",
    45: "立夏",
    60: "小満",
    75: "芒種",
    90: "夏至",
    105: "小暑",
    120: "大暑",
    135: "立秋",
    150: "処暑",
    165: "白露",
    180: "秋分",
    195: "寒露",
    210: "霜降",
    225: "立冬",
    240: "小雪",
    255: "大雪",
    270: "冬至",
    285: "小寒",
    300: "大寒",
    315: "立春",
    330: "雨水",
    345: "啓蟄",
}


def _check_int(value, name):
    """
    {
      "責務": "引数が int（bool を除く）であることを確かめる",
      "処理": "型が違えば TypeError を送出する",
      "引数": {"value": "確かめる値", "name": "エラーメッセージに出す引数名"},
      "戻り値": "なし",
      "例外": "TypeError: int ではない場合"
    }
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください: {type(value).__name__}")


def _to_utc_naive(dt):
    """
    {
      "責務": "datetime を UTC の naive な datetime に揃える",
      "処理": "aware な datetime は UTC に換算して tzinfo を外す。naive な datetime はそのまま UTC とみなす",
      "引数": {"dt": "変換する datetime"},
      "戻り値": "UTC の naive な datetime",
      "例外": "なし"
    }
    """
    if dt.tzinfo is not None and dt.utcoffset() is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def solar_longitude(dt):
    """
    {
      "責務": "日時の太陽黄経を返す",
      "処理": "dt を UTC とみなして J2000.0 からの日数を求め、Meeus の低精度の式で太陽の見かけの黄経を計算し、0 以上 360 未満に正規化する",
      "引数": {"dt": "datetime。naive は UTC とみなし、aware は UTC に換算する"},
      "戻り値": "太陽黄経（度、0 以上 360 未満の float）",
      "例外": {"TypeError": "dt が datetime でない場合"},
      "補足": "精度は日単位の目安。計算式の出典は Meeus『Astronomical Algorithms』の低精度の式"
    }
    """
    if not isinstance(dt, datetime):
        raise TypeError(f"dt は datetime で指定してください: {type(dt).__name__}")

    utc = _to_utc_naive(dt)
    # J2000.0 からの経過日数（ユリウス世紀の計算に使う）
    days = (utc - _J2000).total_seconds() / 86400.0
    # ユリウス世紀数（J2000.0 基準）
    t = days / 36525.0

    # 太陽の平均黄経（度）
    mean_longitude = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    # 太陽の平均近点角（度）
    mean_anomaly = 357.52911 + 35999.05029 * t - 0.0001537 * t * t
    m = math.radians(mean_anomaly)
    # 中心差（度）
    center = (
        (1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m)
        + (0.019993 - 0.000101 * t) * math.sin(2 * m)
        + 0.000289 * math.sin(3 * m)
    )
    # 真の黄経（度）
    true_longitude = mean_longitude + center
    # 黄経章動と光行差による補正を加えた見かけの黄経（度）
    omega = math.radians(125.04 - 1934.136 * t)
    apparent = true_longitude - 0.00569 - 0.00478 * math.sin(omega)

    result = apparent % 360.0
    # 負の微小値を丸めたときに 360.0 になる場合を 0.0 に寄せる
    if result >= 360.0:
        result = 0.0
    return result


def _signed_diff(longitude, degree):
    """
    {
      "責務": "太陽黄経と目標の度の差を -180 以上 180 未満で返す",
      "処理": "差を -180 から 180 の範囲に正規化する。符号の変わり目で節気の通過を判定するために使う",
      "引数": {"longitude": "太陽黄経（度）", "degree": "目標の度"},
      "戻り値": "差（度、-180 以上 180 未満の float）",
      "例外": "なし"
    }
    """
    return (longitude - degree + 180.0) % 360.0 - 180.0


def find_solar_term_date(year, degree):
    """
    {
      "責務": "その年に太陽黄経が指定の度になる最初の日時（UTC）を返す",
      "処理": "年初から翌年の年初までを 1 日ずつ走査し、差の符号が負から非負に変わった日を見つける。その 1 日の区間を 1 秒の精度まで二分法で絞り込む",
      "引数": {
        "year": "対象の年（int、1900 以上 2100 以下）",
        "degree": "太陽黄経の度（int、15 の倍数で 0 以上 345 以下）"
      },
      "戻り値": "UTC の naive な datetime（1 秒の精度）",
      "例外": {
        "TypeError": "year または degree が int でない場合（bool も不可）",
        "ValueError": "year が 1900〜2100 の範囲外、または degree が 15 の倍数でない・0〜345 の範囲外の場合"
      },
      "補足": "太陽は 1 日におよそ 1 度進むため、1 日刻みの走査で通過を取りこぼさない。各度は暦年内に 1 回だけ通過する"
    }
    """
    _check_int(year, "year")
    _check_int(degree, "degree")
    if not 1900 <= year <= 2100:
        raise ValueError(f"year は 1900 以上 2100 以下で指定してください: {year}")
    if degree % 15 != 0 or not 0 <= degree <= 345:
        raise ValueError(f"degree は 15 の倍数（0〜345）で指定してください: {degree}")

    start = datetime(year, 1, 1)
    end = datetime(year + 1, 1, 1)

    # 1 日刻みで走査し、差が負から非負に変わった区間を探す
    lo = start
    lo_diff = _signed_diff(solar_longitude(lo), degree)
    hi = lo
    while hi < end:
        hi = lo + timedelta(days=1)
        hi_diff = _signed_diff(solar_longitude(hi), degree)
        if lo_diff < 0.0 <= hi_diff:
            break
        lo, lo_diff = hi, hi_diff
    else:
        # 走査範囲内で通過しなかった場合は、理論上ありえないがエラーにする
        raise ValueError(f"year {year} に degree {degree} の通過が見つかりません")

    # 区間 [lo, hi] を 1 秒の精度まで二分法で絞り込む
    while (hi - lo).total_seconds() > 1.0:
        mid = lo + (hi - lo) / 2
        mid_diff = _signed_diff(solar_longitude(mid), degree)
        if mid_diff < 0.0:
            lo = mid
        else:
            hi = mid
    return hi.replace(microsecond=0)


def solar_term_name(degree):
    """
    {
      "責務": "15 の倍数の度に対応する二十四節気の名前を返す",
      "処理": "節気名の対応表から度を引く",
      "引数": {"degree": "太陽黄経の度（int、15 の倍数で 0 以上 345 以下）"},
      "戻り値": "節気名（例: 0 のとき「春分」）",
      "例外": {
        "TypeError": "degree が int でない場合（bool も不可）",
        "ValueError": "degree が 15 の倍数でない、または 0〜345 の範囲外の場合"
      },
      "補足": "対応表は 24 件。0 春分、15 清明、…、345 啓蟄"
    }
    """
    _check_int(degree, "degree")
    if degree % 15 != 0 or not 0 <= degree <= 345:
        raise ValueError(f"degree は 15 の倍数（0〜345）で指定してください: {degree}")
    return _SOLAR_TERM_NAMES[degree]
