# jp_weekday（Python）

日付から日本語の曜日（「日」「月」など。`long=True` なら「月曜日」）を求め、土曜と日曜かどうかを判定する Python のライブラリです。標準ライブラリの `datetime` だけを使い、外部依存はありません。対応する Python は 3.8 以上です。

設計は [jp-weekday.md](../../../docs/libraries/jp-weekday.md) を参照してください。

## 導入

このフォルダの `jp_weekday` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_weekday import weekday_ja, is_weekend
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
import datetime
from jp_weekday import weekday_ja, is_weekend

weekday_ja(datetime.date(2026, 12, 20))              # "日"（日曜）
weekday_ja(datetime.date(2026, 12, 20), long=True)   # "日曜日"
weekday_ja(datetime.date(2026, 12, 14))              # "月"（月曜）
is_weekend(datetime.date(2026, 12, 19))              # True（土曜）
is_weekend(datetime.date(2026, 12, 18))              # False（金曜）
```

引数は次のとおりです。

| 関数 | 引数 | 意味 | 省略時 |
| --- | --- | --- | --- |
| `weekday_ja` | `day` | 曜日を求める日付（`datetime.date`） | 必須 |
| `weekday_ja` | `long` | `True` なら「月曜日」のように「曜日」を付ける（bool のみ） | `False` |
| `is_weekend` | `day` | 判定する日付（`datetime.date`） | 必須 |

日本語の別名は次のとおりです。

```python
import 日本語

日本語.曜日(datetime.date(2026, 12, 20))      # weekday_ja と同じ
日本語.週末か(datetime.date(2026, 12, 19))    # is_weekend と同じ
```

## 規則

- 入力は `datetime.date` です。`datetime.datetime` を渡した場合は、日付部分（`.date()`）だけを使います。
- それ以外の型（文字列・整数・`None` など）は `TypeError` になります。
- `weekday_ja` の `long` は bool だけを受け付けます。bool 以外は `TypeError` になります。
- 曜日の名前は「日」「月」「火」「水」「木」「金」「土」です。並びは日曜から土曜の順です。
- 曜日は `isoweekday()`（月曜 = 1 … 土曜 = 6、日曜 = 7）で判定します。日曜は 1 週間の最後（7）として扱います。
- `is_weekend` は、土曜（6）または日曜（7）なら `True`、平日なら `False` を返します。
- 祝日は判定しません。祝日の判定は `jp_holiday` を使ってください。
