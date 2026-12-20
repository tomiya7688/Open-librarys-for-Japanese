# jp_constellation（Python）

誕生日（月と日）から、日本でよく使われる 12 星座（西洋占星術の太陽星座）を求める小さなライブラリです。標準ライブラリだけで動きます。

設計の正本は [docs/libraries/jp-constellation.md](../../../docs/libraries/jp-constellation.md) です。

## 使い方

```python
import datetime
from jp_constellation import Constellation, all_constellations, constellation, constellation_of

constellation(3, 21)                       # Constellation(name='牡羊座', english='Aries', start=(3, 21))
constellation_of(datetime.date(2000, 1, 1)) # 山羊座の Constellation
all_constellations()                       # 12 件の Constellation のリスト（表の順）
```

日本語の別名も使えます。

```python
import 日本語

日本語.星座(7, 23)                          # constellation と同じ
日本語.生年月日の星座(datetime.date(2000, 8, 23))  # constellation_of と同じ
日本語.全星座()                             # all_constellations と同じ
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `constellation(month, day)` | `星座` | 月と日から星座（`Constellation`）を返す |
| `constellation_of(date)` | `生年月日の星座` | `datetime.date` から星座を返す |
| `all_constellations()` | `全星座` | 12 星座を区切りの順に返す |

`Constellation` は、次の 3 つを持つ不変のデータ（frozen の dataclass）です。

- `name`: 日本語の名前（例: `牡羊座`）
- `english`: 英語の名前（例: `Aries`）
- `start`: 星座の開始の `(月, 日)`（例: `(3, 21)`）

## 区切りの表

| 星座 | 開始 | 英語 |
| --- | --- | --- |
| 牡羊座 | 3/21 | Aries |
| 牡牛座 | 4/20 | Taurus |
| 双子座 | 5/21 | Gemini |
| 蟹座 | 6/22 | Cancer |
| 獅子座 | 7/23 | Leo |
| 乙女座 | 8/23 | Virgo |
| 天秤座 | 9/23 | Libra |
| 蠍座 | 10/23 | Scorpio |
| 射手座 | 11/22 | Sagittarius |
| 山羊座 | 12/22 | Capricorn |
| 水瓶座 | 1/20 | Aquarius |
| 魚座 | 2/19 | Pisces |

## 規則

- **区切りの日は新しい星座になります。** 例: 3/21 は牡羊座、3/20 は魚座です。
- **1 月 1 日〜1 月 19 日は山羊座です。** 1 月 1 日と 12 月 31 日はどちらも山羊座です。
- **2 月 29 日は魚座として扱います。** うるう年かどうかに関係なく、2 月 29 日は魚座です。年は使わず、月と日だけで決まります。
- **存在しない日付は `ValueError` です。** 2/30 や 4/31 などが対象です。月が 1〜12 でない、日が 1〜31 でないときも `ValueError` です。
- **型が違うと `TypeError` です。** 月と日は `int` である必要があり、`bool` は受け付けません。`constellation_of` は `datetime.date`（`datetime.datetime` を含む）以外を受け付けません。
- `datetime.datetime` を渡した場合は、日付部分だけを使います（時刻は無視します）。
- `all_constellations()` は毎回新しいリストを返します。

## テスト

```bash
cd /path/to/Open-librarys-for-Japanese
python3 -m unittest discover -s Python/original/jp_constellation -p "test_*.py"
```
