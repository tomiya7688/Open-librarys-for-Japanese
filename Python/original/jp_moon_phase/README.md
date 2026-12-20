# jp_moon_phase（Python）

日付から月齢（新月からの経過日数）を近似し、月相名（新月・上弦・満月・下弦）を返す小さなライブラリです。標準ライブラリ（`datetime`）のみを使います。

設計の正本は `docs/libraries/jp-moon-phase.md` です。

## 使い方

```python
import datetime
from jp_moon_phase import moon_age, moon_phase_name

age = moon_age(datetime.date(2000, 1, 6))   # 0.0（基準の新月）
name = moon_phase_name(age)                  # "新月"

# 日本語の別名（同じ関数）
from 日本語 import 月齢, 月相名
月相名(月齢(datetime.date(2000, 1, 13)))     # 月齢 7.0 は 3.7 以上 11.1 未満なので "上弦"
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `moon_age(date)` | `月齢` | 日付（UTC の正午とみなす）の月齢を返す |
| `moon_phase_name(age)` | `月相名` | 月齢から月相名を返す |

## 規則

- 朔望周期は 29.530588853 日です。基準の新月は 2000-01-06 です。
- 月齢は（日付 − 基準の新月）の日数を朔望周期で割った余りです。日付は UTC の正午とみなします。
- `moon_age` の結果は 0 以上 29.530588853 未満の `float` です。基準日より前の日付でも正の値になります。
- `moon_age` は `datetime.date` だけを受け付けます。`datetime.datetime` や文字列などは `TypeError` になります。
- `moon_phase_name` は数値（`int` または `float`。`bool` は除く）を受け付けます。数値以外は `TypeError`、0 未満または 29.6 以上は `ValueError` になります。
- 月相名の区間は次のとおりです。区間の境目は中間の値で分けます。

| 月齢の区間 | 月相名 |
| --- | --- |
| 0 以上 3.7 未満、約 25.815 以上 29.6 未満 | 新月 |
| 3.7 以上 11.1 未満 | 上弦 |
| 11.1 以上 18.45 未満 | 満月 |
| 18.45 以上 約 25.815 未満 | 下弦 |

三日月など、上の表にない名前は返しません。

## 注意

- 天文計算の精度は求めません。朔望周期の平均値による近似です。実際の新月・満月の時刻とはずれます。
- 日の出・月の出は扱いません。時刻や地点も扱いません。

## テスト

```bash
cd /path/to/Open-librarys-for-Japanese
python3 -I -m unittest discover -s Python/original/jp_moon_phase -p "test_*.py"
```
