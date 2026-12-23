# jp_tfidf

分かち書きのない日本語の文書に、文字 n-gram を単位にした TF-IDF の重みを付け、コサイン類似度を計算するライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-tfidf.md` です。

## 使い方

```python
from jp_tfidf import tfidf_vectors, cosine_similarity

docs = ["東京都庁", "東京駅", "大阪府庁"]
vectors = tfidf_vectors(docs)          # 文書ごとの重み（list[dict[str, float]]）
cosine_similarity(vectors[0], vectors[1])  # 0.0 から 1.0 の類似度
```

日本語の名前でも使えます。

```python
import 日本語

日本語.TFIDFベクトル(docs)
日本語.コサイン類似度(vectors[0], vectors[1])
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `tfidf_vectors(documents, n=2)` | `TFIDFベクトル` | 文書ごとの n-gram の重み辞書を `list[dict[str, float]]` で返す |
| `cosine_similarity(u, v)` | `コサイン類似度` | 2 つのベクトルのコサイン類似度（0.0 から 1.0）を返す |

- 文書の順番どおりに結果を返します。
- `documents` が空の list のときは、空の list を返します。
- 2 文字未満の文書は、空の dict になります。

## 計算の方針

- トークンは、隣接する n 文字（文字 n-gram）です。既定の n は 2 です。
- tf は `1 + log(出現回数)`、idf は `log(N / df) + 1` です。重みは tf と idf の積です。N は文書の数、df はその n-gram を含む文書の数です。
- 式は Salton と Buckley（1988）の TF-IDF の手法の説明から、自前で書いています。
- 重みそのものは正規化しません。文書の長さの違いは、コサイン類似度で吸収します。
- 空のベクトルとの類似度は 0.0 です。長さが 0 のベクトルとの類似度も 0.0 です。

## 引数の規則

- `documents` は `str` の `list` です。違う型は `TypeError` になります。
- `n` は 1 以上の `int` です。`bool` は `TypeError`、1 未満は `ValueError` になります。
- `cosine_similarity` の `u` と `v` は、`str` を鍵、数値（`bool` を除く）を値とする `dict` です。違う型は `TypeError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_tfidf -p "test_*.py" -v
```
