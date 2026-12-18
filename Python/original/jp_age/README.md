# jp_age（Python）

生年月日と基準日から、満年齢・数え年・年齢区分を求める Python のライブラリです。標準ライブラリの `datetime` だけを使います。外部依存はありません。

設計は [jp-age.md](../../../docs/libraries/jp-age.md) を参照してください。

## 導入

このフォルダの `jp_age` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_age import full_age, kazoe_age, age_group
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
import datetime
from jp_age import full_age, kazoe_age, age_group

birth = datetime.date(2000, 6, 15)
today = datetime.date(2020, 6, 14)

full_age(birth, today)        # 19（誕生日の前日なので満年齢は 19）
kazoe_age(birth, today)       # 21（数え年は誕生日に関係なく年の差に 1 を足す）
age_group(full_age(birth, today))  # "成人"
```

日本語の別名は次のとおりです。

```python
import datetime
import 日本語

日本語.満年齢(datetime.date(2000, 6, 15), datetime.date(2020, 6, 15))  # 20
日本語.数え年(datetime.date(2000, 6, 15), datetime.date(2020, 6, 15))  # 21
日本語.年齢区分(70)                                                    # "高齢者"
```

## 計算の規則

- 満年齢は、基準日の年から生年を引きます。基準日が誕生日より前なら、さらに 1 を引きます。
- 2 月 29 日生まれは、平年では 3 月 1 日を誕生日とみなします。閏年では 2 月 29 日です。
- 数え年は、基準日の年から生年を引いて 1 を足します。誕生日には関係しません。
- 年齢区分は次のとおりです。
  - 18 歳未満: 「未成年」
  - 18 歳以上 65 歳未満: 「成人」
  - 65 歳以上: 「高齢者」

## 制限

- 生年月日と基準日は `datetime.date` だけを受け付けます。`datetime.datetime` や文字列、`bool` などは `TypeError` になります。
- 基準日が生年月日より前の場合は `ValueError` になります。
- `age_group` の年齢は 0 以上の `int` だけを受け付けます。負の値は `ValueError`、`bool` や小数、文字列は `TypeError` になります。
- 年齢の数え方は日本の法律上の満年齢に従います。時刻やタイムゾーンは扱いません（日付だけで計算します）。
- 対応する Python は 3.8 以上です。
