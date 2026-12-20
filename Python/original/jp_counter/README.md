# jp_counter（Python）

名詞に合う助数詞（人・本・枚など）を返し、数と組み合わせて「3冊」のような文字列を作る Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。

設計は [jp-counter.md](../../../docs/libraries/jp-counter.md) を参照してください。

## 導入

このフォルダの `jp_counter` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_counter import counter_for, format_count
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_counter import counter_for, format_count

counter_for("本")          # "本"（名詞「本」に合う助数詞）
format_count(3, "冊")      # "3冊"（数は半角の数字のまま、助数詞を続ける）
format_count(0, "人")      # "0人"
```

関数は次のとおりです。

| 関数 | 引数 | 戻り値 |
| --- | --- | --- |
| `counter_for(noun)` | `noun`: 名詞（str） | 助数詞（str） |
| `format_count(number, noun)` | `number`: 数（0 以上の int）。`noun`: 名詞（str） | 数と助数詞を続けた文字列（str） |

日本語の別名は次のとおりです。英語名と同じ関数オブジェクトです。

```python
import 日本語

日本語.助数詞("本")          # counter_for と同じ
日本語.数量表記(3, "冊")      # format_count と同じ
```

## 助数詞の表

名詞と助数詞は同じ字です。表にない名詞は `ValueError` になります。

| 名詞 | 助数詞 |
| --- | --- |
| 人 | 人 |
| 本 | 本 |
| 枚 | 枚 |
| 匹 | 匹 |
| 台 | 台 |
| 冊 | 冊 |
| 個 | 個 |
| 杯 | 杯 |
| 足 | 足 |
| 軒 | 軒 |

## 規則

- 名詞は str です。str 以外は `TypeError` になります。表にない名詞は `ValueError` になります。
- `format_count` の数は int です。bool（`True`・`False`）と int 以外（str・小数など）は `TypeError` になります。負の数は `ValueError` になります。
- `format_count` は数を半角の数字のまま書きます（例: `3冊`）。漢数字や全角の数字には変換しません。
- `format_count` の名詞の検査は `counter_for` に任せます。

## 制限

- 特別な読みは扱いません。たとえば「一人」「二人」「一本」などの読みの変化は行わず、数は必ず半角の数字で書きます（`format_count(1, "人")` は `"1人"`、`format_count(2, "人")` は `"2人"`）。
- 表は上の 10 種類だけです。表にない名詞の助数詞は返しません。
- 助数詞の追加・読みの変化の対応は、このライブラリの範囲外です。
