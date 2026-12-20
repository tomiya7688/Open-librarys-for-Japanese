# jp_daiji（Python）

金額を大字（壱・弐・参 など）の漢数字で書く Python のライブラリです。領収書や契約書の金額欄で使う書き方を作ります。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。

設計は [jp-daiji.md](../../../docs/libraries/jp-daiji.md) を参照してください。

## 導入

このフォルダの `jp_daiji` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_daiji import to_daiji_amount
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_daiji import to_daiji_amount

to_daiji_amount(0)          # "零"
to_daiji_amount(1)          # "壱"
to_daiji_amount(10)         # "壱拾"
to_daiji_amount(1234)       # "壱阡弐佰参拾肆"
to_daiji_amount(10000)      # "壱萬"
to_daiji_amount(12345678)   # "壱阡弐佰参拾肆萬伍阡陸佰漆拾捌"
```

日本語の別名は次のとおりです。`大字金額` は `to_daiji_amount` と同じ関数です。

```python
import 日本語

日本語.大字金額(1234)  # "壱阡弐佰参拾肆"
```

## 引数と範囲

| 引数 | 意味 | 範囲 |
| --- | --- | --- |
| `number` | 大字にする金額 | 0 以上 10^12 未満の int |

- 入力は int だけです。bool・float・文字列などは `TypeError` になります。
- 0 未満または 10^12 以上は `ValueError` になります。
- 出力に「円」は付けません。

## 書き方の規則

- 0 は「零」と書きます。
- 4 桁ずつ区切り、下の区切りから順に「萬（10^4）」「億（10^8）」の単位を付けます。区切りの値が 0 の単位は書きません。
- 区切りの中は「阡（1000）・佰（100）・拾（10）」の単位で書きます。0 の桁は書きません。
- どの桁の 1 も「壱」と書きます（壱拾・壱佰・壱阡・壱萬）。
- 数字の大字は 0 零、1 壱、2 弐、3 参、4 肆、5 伍、6 陸、7 漆、8 捌、9 玖です。
- 0 以上 10^12 未満のため、「兆」の単位は実際には付きません。

## テスト

このフォルダで次のコマンドを実行します。リポジトリのルートから実行する場合は、`-s` でこのフォルダを指定します。

```bash
python3 -I -m unittest discover -s Python/original/jp_daiji -p "test_*.py"
```
