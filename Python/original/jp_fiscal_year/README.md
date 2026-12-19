# jp_fiscal_year（Python）

日本の会計年度（4 月始まり）と、年度の四半期を求める Python のライブラリです。日付から年度を求め、年度の開始日と終了日、四半期、「2026年度」の形式の表記を返します。外部依存はなく、標準ライブラリの `datetime` だけを使います。

設計は [jp-fiscal-year.md](../../../docs/libraries/jp-fiscal-year.md) を参照してください。

## 導入

このフォルダの `jp_fiscal_year` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_fiscal_year import fiscal_year, fiscal_range, fiscal_quarter, fiscal_label
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
import datetime
from jp_fiscal_year import fiscal_year, fiscal_range, fiscal_quarter, fiscal_label

fiscal_year(datetime.date(2026, 3, 31))    # 2025（2025 年度に属する）
fiscal_year(datetime.date(2026, 4, 1))     # 2026（2026 年度の初日）
fiscal_range(2026)                         # (date(2026, 4, 1), date(2027, 3, 31))
fiscal_quarter(datetime.date(2026, 7, 1))  # 2（第 2 四半期）
fiscal_label(datetime.date(2026, 3, 31))   # "2025年度"
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.年度(datetime.date(2026, 3, 31))           # fiscal_year と同じ
日本語.年度の範囲(2026)                           # fiscal_range と同じ
日本語.年度の四半期(datetime.date(2026, 7, 1))    # fiscal_quarter と同じ
日本語.年度の表記(datetime.date(2026, 4, 1))      # fiscal_label と同じ
```

## 公開する関数

| 関数 | 日本語の別名 | 引数 | 戻り値 |
| --- | --- | --- | --- |
| `fiscal_year(date)` | `年度` | 日付（`datetime.date`） | 年度（開始年）の `int` |
| `fiscal_range(year)` | `年度の範囲` | 年度（`int`、1900〜2099） | `(開始日, 終了日)` の `tuple` |
| `fiscal_quarter(date)` | `年度の四半期` | 日付（`datetime.date`） | 年度内の四半期（1〜4）の `int` |
| `fiscal_label(date)` | `年度の表記` | 日付（`datetime.date`） | `"2026年度"` 形式の `str` |

## 規則

- 年度は開始年で表します。4 月 1 日から翌年 3 月 31 日までを 1 年度とします。
  - 2026 年 3 月 31 日は 2025 年度です。
  - 2026 年 4 月 1 日は 2026 年度です。
  - 1 月から 3 月の日付は、前の年度に属します。
- 四半期は次のとおりです。
  - 4〜6 月は第 1 四半期（1）です。
  - 7〜9 月は第 2 四半期（2）です。
  - 10〜12 月は第 3 四半期（3）です。
  - 1〜3 月は第 4 四半期（4）です。
- `fiscal_range(year)` の終了日は、翌年 3 月 31 日です。
- 入力は `datetime.date` です。`datetime.datetime` を渡すと、日付部分だけを使います（時刻は無視します）。
- 文字列は受け付けません（`TypeError`）。

## 範囲と例外

年度は 1900 年から 2099 年の範囲に限ります。

| 状況 | 例外 |
| --- | --- |
| 日付でも `datetime` でもない値（文字列・`None`・整数など） | `TypeError` |
| `fiscal_range` に `bool`、小数、文字列を渡した | `TypeError` |
| `fiscal_range` の年が 1900 未満・2099 より大きい | `ValueError` |
| `fiscal_year`・`fiscal_label` が求めた年度が 1900 未満・2099 より大きい | `ValueError` |

例として、`fiscal_year(datetime.date(1900, 3, 31))` は 1899 年度になるため `ValueError` です。`fiscal_year(datetime.date(2100, 4, 1))` は 2100 年度になるため `ValueError` です。`fiscal_quarter` は月だけで決まるため、範囲の検査はありません。

## 注意

- うるう年の 2 月 29 日は、その 2 月が属する年度（例: 2028 年 2 月 29 日は 2027 年度）に含まれます。2027 年度は 366 日、2028 年度は 365 日です。
- 対応する Python は 3.8 以上です（型注釈の評価を遅らせるため `from __future__ import annotations` を使います）。

## テスト

標準ライブラリの `unittest` で確かめます。

```bash
python3 -m unittest discover -s Python/original/jp_fiscal_year -p "test_*.py"
```
