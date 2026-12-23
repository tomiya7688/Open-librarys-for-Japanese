# jp_pagerank

リンクのグラフ（隣接リスト）に PageRank を適用し、各ノードの重要度を計算するライブラリです。標準ライブラリ（`math`）だけで動きます。

設計の正本は `docs/libraries/jp-pagerank.md` です。

## 使い方

```python
from jp_pagerank import pagerank, rank_nodes

graph = {"a": ["b"], "b": ["c"], "c": ["a"]}
pagerank(graph)     # {"a": 1/3, "b": 1/3, "c": 1/3}（合計は 1）
rank_nodes(graph)   # [("a", ...), ("b", ...), ("c", ...)] のように高い順
```

日本語の名前でも使えます。

```python
import 日本語

日本語.PageRank(graph)
日本語.順位付け(graph)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `pagerank(graph, damping=0.85, tol=1e-10, max_iter=100)` | `PageRank` | 各ノードの重要度を `dict[str, float]` で返す（合計は 1） |
| `rank_nodes(graph, damping=0.85, tol=1e-10, max_iter=100)` | `順位付け` | 重要度の高い順に `(ノード, 値)` の list を返す |

## 引数と規則

- `graph` は `dict[str, list[str]]`（隣接リスト）です。リンク先に現れて、キーに無いノードは自動で追加します。
- ダングリングノード（出リンクが無いノード）の質量は、全ノードに均等に配分します。
- `damping` は 0 より大きく 1 未満です。範囲外と NaN は `ValueError` になります。
- `tol` は 0 以上です。`max_iter` は 1 以上の `int` です。
- 空のグラフは、`pagerank` では空の dict、`rank_nodes` では空の list を返します。
- 型が違う（`bool` を含む）ときは `TypeError` になります。

## 計算の方針

- 式は Brin と Page（1998）の PageRank です。べき乗法で繰り返し、前回との差の最大値が `tol` 以下になったら止めます。
- リンクの重複は別々の辺として数えます。
- `max_iter` 回に達したときは、そのときの値を返します（エラーにはしません）。
- 同点のときは、グラフの登録順（キーの順、その後にリンク先の出現順）を保ちます。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_pagerank -p "test_*.py" -v
```
