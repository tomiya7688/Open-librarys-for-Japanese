# jp_ruby_strip（Python）

HTML の `<ruby>` タグからルビを取り除き、本文を取り出す Python のライブラリです。`jp_ruby` の逆変換です。外部依存はなく、標準ライブラリの `html.parser`（`HTMLParser`）だけを使います。対応する Python は 3.8 以上です。

設計は [jp-ruby-strip.md](../../../docs/libraries/jp-ruby-strip.md) を参照してください。

## 導入

このフォルダの `jp_ruby_strip` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_ruby_strip import strip_ruby, extract_ruby
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_ruby_strip import strip_ruby, extract_ruby

strip_ruby("<ruby>漢字<rt>かんじ</rt></ruby>")
# '漢字'
strip_ruby("<ruby>漢字<rp>（</rp><rt>かんじ</rt><rp>）</rp></ruby>です")
# '漢字です'
strip_ruby("<b>太字</b>の<ruby>漢字<rt>かんじ</rt></ruby>")
# '<b>太字</b>の漢字'
extract_ruby("<ruby>漢字<rt>かんじ</rt></ruby>")
# [('漢字', 'かんじ')]
extract_ruby("<ruby>東<rt>とう</rt></ruby>京<ruby>都<rt>と</rt></ruby>")
# [('東', 'とう'), ('都', 'と')]
```

日本語の別名は次のとおりです。

| 英語名 | 日本語の別名 |
| --- | --- |
| `strip_ruby` | `ルビ除去` |
| `extract_ruby` | `ルビ抽出` |

```python
import 日本語

日本語.ルビ除去("<ruby>漢字<rt>かんじ</rt></ruby>")   # '漢字'
日本語.ルビ抽出("<ruby>漢字<rt>かんじ</rt></ruby>")   # [('漢字', 'かんじ')]
```

## 引数と戻り値

| 関数 | 引数 | 戻り値 |
| --- | --- | --- |
| `strip_ruby(html_text)` | `html_text`: HTML の文字列（str） | ruby の `rt` と `rp` の中身を除き、`ruby` と `rb` のタグを除いた str。ruby 以外のタグと文字は元のまま残す |
| `extract_ruby(html_text)` | `html_text`: HTML の文字列（str） | `(本文, ルビ)` の tuple のリスト。ruby の出現順。ruby が無ければ `[]` |

## 本文とルビの決め方

- 本文は `rb` の中身です。`rb` が無いときは、ruby の直接の本文のうち `rt` と `rp` を除いた部分です。
- ルビは `rt` の中身です。`rt` が無いときは空文字列になります。
- `extract_ruby` の本文とルビには、実体参照（`&amp;` など）を戻した文字を入れます。タグは含みません。

## 残すものと除くもの

- `strip_ruby` は、`ruby` と `rb` のタグを除き、`rt` と `rp` は中身ごと除きます。
- ruby 以外のタグ（`<b>` など）、コメント、実体参照は元の書き方のまま残します。
- ruby の外にある `rt` や `rp` は、注釈として扱わず通常のタグとして残します。

## エラー

| 条件 | 例外 |
| --- | --- |
| `html_text` が str でない（`bytes` や `None` を含む） | `TypeError` |
| 終了タグのない `<ruby>` がある（親の終了タグで暗黙に閉じられた場合を含む） | `ValueError` |

## テスト

このフォルダで次のコマンドを実行します。リポジトリのルートから実行する場合は、次のとおりです。

```bash
python3 -I -m unittest discover -s Python/original/jp_ruby_strip -p "test_*.py"
```
