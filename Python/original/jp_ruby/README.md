# jp_ruby（Python）

漢字に振り仮名（ルビ）を付ける HTML の `<ruby>` タグを作る Python のライブラリです。入力の文字列はすべてエスケープするため、HTML の注入を防ぎます。外部依存はなく、標準ライブラリの `html` だけを使います。対応する Python は 3.8 以上です。

設計は [jp-ruby.md](../../../docs/libraries/jp-ruby.md) を参照してください。

## 導入

このフォルダの `jp_ruby` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_ruby import ruby, ruby_text, escape
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_ruby import ruby, ruby_text, escape

ruby("漢字", "かんじ")                  # '<ruby>漢字<rt>かんじ</rt></ruby>'
ruby("漢字", None)                     # '漢字'（読みが無いので本文だけ）
ruby_text([("漢字", "かんじ"), ("の", None), ("字", "じ")])
                                       # '<ruby>漢字<rt>かんじ</rt></ruby>の<ruby>字<rt>じ</rt></ruby>'
escape("<script>")                     # '&lt;script&gt;'
```

日本語の別名は次のとおりです。

| 英語名 | 日本語の別名 |
| --- | --- |
| `ruby` | `ルビ` |
| `ruby_text` | `ルビ文` |
| `escape` | `エスケープ` |

```python
import 日本語

日本語.ルビ("漢字", "かんじ")          # '<ruby>漢字<rt>かんじ</rt></ruby>'
```

## 引数と戻り値

| 関数 | 引数 | 戻り値 |
| --- | --- | --- |
| `ruby(base, reading=None)` | `base`: 本文（空でない str）。`reading`: 読み（str）。`None` または空文字列なら振り仮名を付けない | `<ruby>本文<rt>読み</rt></ruby>` の形の str。読みが無いときは本文だけ |
| `ruby_text(pairs)` | `pairs`: `(本文, 読み)` の 2 要素の tuple を並べた反復可能オブジェクト | 各組の `ruby` の結果を連結した str。組が無ければ `""` |
| `escape(text)` | `text`: エスケープする str | `html.escape(text, quote=True)` の結果 |

## エスケープの範囲

`ruby` と `ruby_text` は、`<rt>` の外の本文も `<rt>` の中の読みも、必ずエスケープします。エスケープするのは次の 5 文字です。

| 文字 | 変換後 |
| --- | --- |
| `&` | `&amp;` |
| `<` | `&lt;` |
| `>` | `&gt;` |
| `"` | `&quot;` |
| `'` | `&#x27;` |

そのため、`<script>` などのタグは HTML としては出ず、文字として表示されます。

## 読みが無い場合

- `reading` が `None` または空文字列のときは、`<ruby>` と `<rt>` を付けず、本文をエスケープしたものだけを返します。
- `ruby_text` でも、読みが無い組は本文だけを出します。

## エラー

| 条件 | 例外 |
| --- | --- |
| `base` が空文字列 | `ValueError` |
| `base` が str でない | `TypeError` |
| `reading` が str でなく、`None` でもない | `TypeError` |
| `text`（`escape`）が str でない | `TypeError` |
| `ruby_text` の組が 2 要素の tuple でない | `ValueError` |

## テスト

このフォルダで次のコマンドを実行します。リポジトリのルートから実行する場合は、次のとおりです。

```bash
python3 -m unittest discover -s Python/original/jp_ruby -p "test_*.py"
```
