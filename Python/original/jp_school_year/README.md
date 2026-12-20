# jp_school_year（Python）

生年月日と基準日から、日本の学年（4 月 2 日始まり）と学齢を求め、学年から学校区分（未就学・小学校・中学校・高等学校・大学等）を求める Python のライブラリです。外部依存はなく、標準ライブラリの `datetime` だけを使います。対応する Python は 3.8 以上です。

設計は [jp-school-year.md](../../../docs/libraries/jp-school-year.md) を参照してください。

## 導入

このフォルダの `jp_school_year` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_school_year import school_grade, school_stage, school_age
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
import datetime
from jp_school_year import school_grade, school_stage, school_age

birth = datetime.date(2001, 4, 2)
on = datetime.date(2007, 4, 2)

school_grade(birth, on)     # 1（小学 1 年）
school_stage(1)             # "小学校"
school_age(birth, on)       # 6（4 月 1 日時点の満年齢）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.学年(birth, on)      # school_grade と同じ
日本語.学校区分(1)          # school_stage と同じ
日本語.学齢(birth, on)      # school_age と同じ
```

## 関数

| 関数 | 日本語の別名 | 戻り値 |
| --- | --- | --- |
| `school_grade(birth, on)` | `学年` | 学年の整数。小学 1 年が 1、未就学は 0 以下 |
| `school_stage(grade)` | `学校区分` | `"未就学"`・`"小学校"`・`"中学校"`・`"高等学校"`・`"大学等"` のいずれか |
| `school_age(birth, on)` | `学齢` | 学齢の整数。4 月 1 日時点の満年齢 |

引数は次のとおりです。

| 引数 | 意味 |
| --- | --- |
| `birth` | 生年月日（`datetime.date`）。`datetime.datetime` を渡すと日付部分だけを使う |
| `on` | 基準日（`datetime.date`）。`datetime.datetime` を渡すと日付部分だけを使う |
| `grade` | 学年の整数（`school_grade` の戻り値） |

## 規則

- 学年は、4 月 2 日〜翌年 4 月 1 日生まれが同じ学年です。
- 基準日の年度は、4 月 2 日から始まります。4 月 1 日は前年度に属します。
- 学年は、その年度の 4 月 2 日に満 6 歳になる年度の 1 年生を 1 とします。基準日が 4 月 2 日になると、学年が 1 つ増えます。
- 学齢は、基準日の年度の終わりの 4 月 1 日（翌年の 4 月 1 日）時点の満年齢です。小学 1 年の学齢は 6 です。
- 学校区分は、学年 0 以下が未就学、1〜6 が小学校、7〜9 が中学校、10〜12 が高等学校、13 以上が大学等です。
- 月と日の比較は整数で行います。うるう年の 2 月 29 日生まれは、2 月の生まれとして扱います（3 月 1 日には変換しません）。

## 入力の扱い

- `birth`・`on` は `datetime.date` または `datetime.datetime` だけを受け付けます。文字列などは `TypeError` になります。
- `on` が `birth` より前の場合は `ValueError` になります。
- `grade` は `int` だけを受け付けます。`True` などの bool、小数、文字列は `TypeError` になります。

## 例

| 生年月日 | 基準日 | 学年 | 学齢 | 学校区分 |
| --- | --- | --- | --- | --- |
| 2001-04-01 | 2007-03-31 | 1 | 6 | 小学校 |
| 2001-04-02 | 2007-03-31 | 0 | 5 | 未就学 |
| 2001-04-02 | 2007-04-02 | 1 | 6 | 小学校 |
| 2001-04-01 | 2007-04-02 | 2 | 7 | 小学校 |

## テスト

```sh
cd /path/to/Open-librarys-for-Japanese
python3 -m unittest discover -s Python/original/jp_school_year -p "test_*.py"
```
