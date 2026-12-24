# jp_rake

日本語の文章からキーワード候補を取り出す、RAKE（Rapid Automatic Keyword Extraction）法の Python ライブラリです。形態素解析は使わず、停止語と句読点で文章を区切ります。

- 出典: Rose, Engel, Cramer & Cowley, "Automatic Keyword Extraction from Individual Documents" (2010)
- 依存: 標準ライブラリのみ（Python 3）

## 使い方

```python
import jp_rake

text = "東京の天気と大阪の天気。"
stopwords = {"の", "と"}

jp_rake.candidate_phrases(text, stopwords)
# ['東京', '天気', '大阪']

jp_rake.rake(text, stopwords)
# [('大阪', 1.0), ('天気', 1.0), ('東京', 1.0)]
```

日本語の別名を使う場合は `日本語` モジュールを読み込みます。別名は英語名と同じ関数です。

```python
import 日本語

日本語.キーワード抽出(text, stopwords)   # rake と同じ
日本語.候補語句(text, stopwords)         # candidate_phrases と同じ
```

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `rake(text, stopwords, max_len=3)` | `list[tuple[str, float]]` | 候補語句をスコアの降順で返す |
| `candidate_phrases(text, stopwords, max_len=3)` | `list[str]` | 停止語で区切った候補語句を、重複を除いて出現順に返す |

| 日本語の別名（`日本語` モジュール） | 英語名 |
|---|---|
| `キーワード抽出` | `rake` |
| `候補語句` | `candidate_phrases` |

## スコアの計算

- 語の区切りは空白です。句の区切りは停止語・句読点（記号を含む）・改行です。
- 語 w のスコアは `deg(w) / freq(w)` です。`freq(w)` は候補句の中での出現数、`deg(w)` は w を含む候補句の語数の合計（w 自身を含む）です。
- 候補句のスコアは、構成語のスコアの和です。
- 並びは、スコアの降順です。同点は候補語句の辞書順です。

## 注意点

- 停止語は利用者が渡します。ライブラリには停止語の一覧を持ちません。停止語が少ないと、助詞や助動詞が候補に残ります。
- 日本語は分かち書きしません。停止語は文字列の途中でも一致するため、「の」を停止語にすると「東京の天気」は「東京」と「天気」に分かれます。一方、「は」のような一文字の停止語は、「はじめ」のような語の一部にも一致します。
- 英字だけの停止語は単語単位で一致します（`a` は `cat` の中では一致しません）。
- 語の一致は大文字と小文字を区別します。`Apple` と `apple` は別の語です。
- `max_len`（既定値 3）を超える語数の句は、分割せずに捨てます。日本語は分かち書きしないため、1つの句がほぼ1語になります。
- 句読点の `'`（アポストロフィ）や `-`（ハイフン）も句の区切りになります。例えば `don't` は `don` と `t` に分かれます。
- 停止語だけの文章は、空のリストを返します。
- 空白を含む停止語は、前後の空白を除いて使います。空になった停止語は無視します。

## 引数の例外

| 例外 | 条件 |
|---|---|
| `ValueError` | `max_len` が 1 未満 |
| `TypeError` | `text` が str でない。`stopwords` が str 単独、または要素が str でない。`max_len` が int でない（bool を含む） |

`stopwords` は str の集合のほか、list や tuple も使えます。

## テスト

リポジトリのこのディレクトリで、次のコマンドを実行します。

```
python3 -I -m unittest discover -s Python/original/jp_rake -p "test_*.py" -v
```
