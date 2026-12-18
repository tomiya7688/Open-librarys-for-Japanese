# yen_format（Python）

金額の整数を「1,234円」のような 3 桁区切りの円表記にし、円表記を整数に戻す Python のライブラリです。標準ライブラリだけを使います。対応する Python は 3.8 以上です。

設計は [yen-format.md](../../../docs/libraries/yen-format.md) を参照してください。

## 導入

このフォルダの `yen_format` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from yen_format import format_yen, parse_yen
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from yen_format import format_yen, parse_yen

format_yen(1234567)     # "1,234,567円"
format_yen(-1234)       # "-1,234円"（負数は半角の「-」）
format_yen(0)           # "0円"

parse_yen("1,234円")    # 1234
parse_yen("￥1,234")    # 1234
parse_yen("－1,234円")  # -1234（全角のマイナス）
parse_yen("１，２３４円") # 1234（全角の数字とカンマ）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.円表記(1234)         # "1,234円"
日本語.円を解析("￥1,234")   # 1234
```

## 関数の規則

- `format_yen(amount)`: 整数を 3 桁ごとにカンマで区切り、末尾に「円」を付けます。負数は先頭に半角の「-」を付けます。
- `parse_yen(text)`: 円記号「￥」「¥」（全角・半角）は符号の前か後のどちらか1か所だけ付けられ（全体で1個まで。「¥¥1234」「¥-¥1234」は ValueError）、末尾の「円」、カンマ、空白を取り除き、整数にします。全角の数字と、全角のマイナス・ハイフン類も読みます。
- `format_yen` の結果を `parse_yen` に渡すと、元の整数に戻ります。

## 制限

- 小数は扱いません。`format_yen` は小数・浮動小数点数を `TypeError` にし、`parse_yen` は「1.5円」を `ValueError` にします。
- 漢数字の読み（「千二百三十四円」など）は扱いません。漢数字は既存の `kanji_numeral` を使ってください。
- `bool` は金額として扱わず、`format_yen` で `TypeError` にします。
- 桁数の上限は持ちません。
- 読めない文字列は `ValueError`、文字列以外は `TypeError` にします。

## テスト

このフォルダで次のコマンドを実行します。

```bash
python3 -m unittest discover -s Python/original/yen_format -p "test_*.py"
```
