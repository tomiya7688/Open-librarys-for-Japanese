# jp_seasonal_greeting（Python）

月（1〜12）に対応する時候の挨拶（「新緑の候」など）を返す Python のライブラリです。手紙やメールの書き出しで、月に合った挨拶を選ぶための表として使います。外部依存はなく、標準ライブラリだけを使います。

設計は [jp-seasonal-greeting.md](../../../docs/libraries/jp-seasonal-greeting.md) を参照してください。

## 導入

このフォルダの `jp_seasonal_greeting` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_seasonal_greeting import seasonal_greeting
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_seasonal_greeting import seasonal_greeting

seasonal_greeting(1)                   # "新春の候"
seasonal_greeting(5)                   # "新緑の候"
seasonal_greeting(12)                  # "寒冷の候"

import 日本語
日本語.時候の挨拶(7)                    # "盛夏の候"（seasonal_greeting と同じ関数）
```

引数は次のとおりです。

| 引数 | 意味 | 省略時 |
| --- | --- | --- |
| `month` | 月。1 以上 12 以下の int | 必須 |

## 対応表

| 月 | 時候の挨拶 |
| --- | --- |
| 1 | 新春の候 |
| 2 | 晩冬の候 |
| 3 | 早春の候 |
| 4 | 陽春の候 |
| 5 | 新緑の候 |
| 6 | 梅雨の候 |
| 7 | 盛夏の候 |
| 8 | 残暑の候 |
| 9 | 初秋の候 |
| 10 | 秋冷の候 |
| 11 | 晩秋の候 |
| 12 | 寒冷の候 |

## 規則

- 入力は int の月です。bool と int 以外は `TypeError` になります。
- 1〜12 以外（0 や 13 など）は `ValueError` になります。
- 戻り値は「の候」を含む形の文字列です。同じ月には常に同じ文字列を返します。

## 名前の決まり

- 英語名 `seasonal_greeting` が正の名前です。日本語の別名 `時候の挨拶` は、同じ関数オブジェクトを指します。

## テスト

このフォルダで次のコマンドを実行します。

```
python3 -I -m unittest discover -s . -p "test_*.py"
```

（リポジトリのルートから実行する場合は `-s Python/original/jp_seasonal_greeting` を指定します。）
