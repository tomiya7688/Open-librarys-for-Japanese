# jp_business_day（Python）

日本の営業日（土曜・日曜・祝日・年末年始を除いた日）を判定し、基準日から営業日を加算・数える Python のライブラリです。祝日の判定は既存の `jp_holiday` を使います。標準ライブラリと `jp_holiday` だけで動きます。対応する Python は 3.8 以上です。

設計は [jp-business-day.md](../../../docs/libraries/jp-business-day.md) を参照してください。

## 導入

このフォルダの `jp_business_day` と、`Python/original/jp_holiday` を、利用するプログラムから import できる場所に置きます。`jp_holiday` が見つからないと import に失敗します。`pip` での配布はしていません。

```python
from jp_business_day import is_business_day, add_business_days, count_business_days
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
import datetime
from jp_business_day import is_business_day, add_business_days, count_business_days

is_business_day(datetime.date(2026, 3, 6))                     # True（金曜）
is_business_day(datetime.date(2026, 2, 11))                    # False（建国記念の日）
add_business_days(datetime.date(2026, 3, 6), 1)                # datetime.date(2026, 3, 9)（金曜の次の営業日は月曜）
add_business_days(datetime.date(2026, 3, 9), -1)               # datetime.date(2026, 3, 6)（n が負なら前に戻る）
count_business_days(datetime.date(2026, 3, 6), datetime.date(2026, 3, 13))  # 5（月〜金）
```

日本語の別名は次のとおりです。

| 英語名 | 日本語の別名 |
| --- | --- |
| `is_business_day` | `営業日か` |
| `add_business_days` | `営業日を加算` |
| `count_business_days` | `営業日数` |

```python
import datetime
import 日本語

日本語.営業日を加算(datetime.date(2026, 3, 6), 1)  # datetime.date(2026, 3, 9)
```

## 関数の仕様

- `is_business_day(date)`: 営業日なら `True`、そうでなければ `False` を返します。
- `add_business_days(date, n)`: 基準日から `n` 営業日後の日付を返します。`n` が負なら前の営業日を返します。基準日自体は数えません。`n` が 0 なら基準日をそのまま返します。
- `count_business_days(start, end)`: `start` の翌日から `end` まで（両端を含む）の営業日の数を返します。`start` と `end` が同じ日なら 0 です。

`count_business_days(start, add_business_days(start, n))` は `n` になります（`n` が 0 以上の場合）。

## 営業日の規則

- 土曜・日曜は営業日ではありません。
- 祝日（振替休日・国民の休日を含む）は営業日ではありません。祝日の判定は `jp_holiday.is_holiday` に任せています。
- 年末年始（12 月 29 日〜1 月 3 日）は営業日ではありません。これは法律で定められた祝日ではなく、一般的な取引の慣行に基づく規則です。

## 入力の扱い

- 日付は `datetime.date` で渡してください。`datetime.datetime` も含め、それ以外の型は `TypeError` です。
- `n` は `int` で渡してください。`bool`（`True` など）は `TypeError` です。
- `count_business_days` で `start` が `end` より後の日付の場合は `ValueError` です。

## 制限

- 対応する年は `jp_holiday` と同じく 2003 年〜2099 年です。範囲外の日付は `jp_holiday` の `ValueError` がそのまま出ます。
- 年末年始の期間は一般的な慣行に基づく固定の規則です。会社や取引先ごとの休業日（夏季休業、創立記念日など）は扱いません。
- 祝日の一覧は `jp_holiday` の規則に従います。`jp_holiday` の対応範囲と制限も引き継ぎます。
- 時刻の概念はありません。時刻付きの値は受け付けません。
