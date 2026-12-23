# jp_bm25

分かち書きのない日本語の文書に、文字 2-gram を単位にした BM25 の検索スコアを付けるライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-bm25.md` です。

## 使い方

```python
from jp_bm25 import bm25_scores, rank_documents

docs = ["東京都庁", "大阪府庁"]
bm25_scores("東京", docs)      # 文書ごとのスコア（list[float]）
rank_documents("東京", docs)   # [(0, スコア), (1, 0.0)] のように高い順
```

日本語の名前でも使えます。

```python
import 日本語

日本語.BM25スコア("東京", docs)
日本語.文書順位("東京", docs)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bm25_scores(query, documents, k1=1.5, b=0.75)` | `BM25スコア` | 文書ごとの BM25 スコアを `list[float]` で返す |
| `rank_documents(query, documents, k1=1.5, b=0.75)` | `文書順位` | スコアの高い順に `(文書の番号, スコア)` を返す |

- 文書の番号は 0 から始まる、`documents` 内の位置です。
- 同点のときは、文書の番号が小さい方を先にします。
- `documents` が空の list のときは、空の結果を返します。

## 計算の方針

- トークンは、隣接する 2 文字（文字 2-gram）です。問い合わせに同じ 2-gram が複数あっても 1 つとして数えます。
- 式は Robertson と Zaragoza『The Probabilistic Relevance Framework: BM25 and Beyond』（2009）の BM25 です。
- IDF は `ln((N - n + 0.5) / (n + 0.5) + 1)` です。+1 を含むため、全文書に含まれても値は正になります。
- 平均文書長が 0（全文書が 2 文字未満）のときは、0 除算を避けるため 1.0 として扱います。
- 問い合わせが 1 文字以下で 2-gram が無いときは、全文書のスコアを 0.0 にします。

## 引数の規則

- `query` は `str`、`documents` は `str` の `list` です。違う型は `TypeError` になります。
- `bool` は数値として扱わず、`TypeError` になります。
- `k1` は 0 以上の有限な数です。`b` は 0.0 以上 1.0 以下の数です。範囲外（NaN と無限大を含む）は `ValueError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_bm25 -p "test_*.py" -v
```
