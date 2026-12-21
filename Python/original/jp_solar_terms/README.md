# jp_solar_terms

二十四節気の日時を太陽黄経から計算する Python ライブラリです。外部ライブラリには依存しません。

## 使い方

```python
import datetime
from jp_solar_terms import solar_longitude, find_solar_term_date, solar_term_name

solar_longitude(datetime.datetime(2000, 3, 20, 7, 35))  # 太陽黄経（度、約 0）
find_solar_term_date(2000, 0)                            # 2000 年の春分（UTC、約 2000-03-20）
solar_term_name(90)                                      # "夏至"
```

日本語の別名も使えます。

```python
import 日本語

日本語.太陽黄経(datetime.datetime(2000, 3, 20, 7, 35))
日本語.節気日時(2000, 90)
日本語.節気名(270)  # "冬至"
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `solar_longitude(dt)` | `太陽黄経` | 日時の太陽黄経（0 以上 360 未満の度）を返す |
| `find_solar_term_date(year, degree)` | `節気日時` | その年に太陽黄経が指定の度になる最初の日時（UTC）を返す |
| `solar_term_name(degree)` | `節気名` | 15 の倍数の度に対応する節気名を返す |

## 規則

- `dt` は naive な datetime を UTC とみなします。aware な datetime は UTC に換算します。
- `find_solar_term_date` は UTC の naive な datetime を、秒の精度で返します。
- `year` は 1900 以上 2100 以下です。範囲外は `ValueError` です。
- `degree` は 15 の倍数（0〜345）だけを受け付けます。それ以外は `ValueError` です。
- 引数の型が違う場合（例: 年に文字列、度に float）は `TypeError` です。`bool` も `int` として扱いません。

## 精度と出典

- 太陽の位置は、Meeus『Astronomical Algorithms』の低精度の式を自前で実装しています。
- 精度は日単位の目安です。分単位の正確さは求めません。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_solar_terms -p "test_*.py" -v
```
