# jp_char_count（Python）

改行と空白を除いた文字数を数え、全角と半角に分けて数える Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。原稿用紙の枚数を求める処理は jp_manuscript の役割で、このライブラリでは扱いません。

設計は [jp-char-count.md](../../../docs/libraries/jp-char-count.md) を参照してください。

## 導入

このフォルダの `jp_char_count` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_char_count import count_characters, count_width
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_char_count import count_characters, count_width

count_characters("あいう abc")                      # 6（空白を除く）
count_characters("あいう abc", count_spaces=True)   # 7（空白を含める）
count_width("あいう abc")                           # (3, 3)（全角 3・半角 3）
count_width("ＡＢＣ")                                # (3, 0)
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.文字数("あいう abc")        # count_characters と同じ
日本語.幅別文字数("あいう abc")    # count_width と同じ
```

## 関数

| 関数 | 引数 | 戻り値 |
| --- | --- | --- |
| `count_characters(text, count_spaces=False)` | `text`: 数える文字列（str）。`count_spaces`: True なら空白・タブ・全角の空白を数える（既定は False） | 文字数（int） |
| `count_width(text)` | `text`: 数える文字列（str） | `(全角の数, 半角の数)` のタプル |

## 規則

- 文字数は、コードポイント単位で数えます。
- 改行（`\r` と `\n`）は、`count_spaces` に関係なく常に数えません。
- 半角の空白・タブと全角の空白（U+3000）は、`count_spaces` が True のときだけ `count_characters` で数えます。既定は False です。
- `count_width` は、改行と半角の空白・タブを全角にも半角にも数えません。U+3000 は全角として数えます。
- 全角の判定は、jp_truncate の簡易表と同じです。次の範囲を全角とします。
  - U+1100〜U+115F、U+2E80〜U+A4CF（ただし U+303F を除く）、U+AC00〜U+D7A3、U+F900〜U+FAFF、U+FE30〜U+FE4F、U+FF00〜U+FF60、U+FFE0〜U+FFE6、U+20000〜U+3FFFD
  - 加えて U+3000 を全角とします。
- 上の範囲に入らない数えるべき文字は半角です。
- 入力が str 以外のときは `TypeError` を送出します。

## 注意

- 全角と半角の数は、表示幅の目安です。実際の表示幅は、表示する環境の文字やフォントに依存します。
- 原稿用紙の枚数や行数は数えません。原稿用紙の枚数は jp_manuscript の役割です。
