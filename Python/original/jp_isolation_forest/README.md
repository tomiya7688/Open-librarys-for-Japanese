# jp_isolation_forest

数値の点群に、孤立化森（Isolation Forest）の外れ値スコアを付けるライブラリです。分布を仮定せず、標準ライブラリ（`math`・`random`・`functools`）だけで動きます。

設計の正本は `docs/libraries/jp-isolation-forest.md` です。

## 使い方

```python
from jp_isolation_forest import IsolationForest, anomaly_scores

points = [[0.0, 0.0], [0.1, 0.2], [0.2, 0.1], [12.0, -9.0]]
anomaly_scores(points)                       # 点ごとのスコア（list[float]、大きいほど外れ値）
IsolationForest(seed=1).fit(points).score(points)
```

日本語の名前でも使えます。

```python
import 日本語

日本語.異常スコア(points)
日本語.孤立化森(seed=1).fit(points).score(points)
```

## 公開する関数とクラス

| 名前 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `IsolationForest(n_trees=100, sample_size=256, seed=0)` | `孤立化森` | `fit(points)` で木を作り、`score(points)` で点ごとのスコアを返す |
| `anomaly_scores(points, n_trees=100, sample_size=256, seed=0)` | `異常スコア` | 同じ点群で学習と採点を行い、点ごとのスコアを返す |

- `fit` は自分自身を返すため、`fit(points).score(points)` と続けて書けます。
- スコアは 0 より大きく 1 以下です。1 に近いほど孤立しやすい外れ値です。

## 計算の方針

- 式と手順は Liu, Ting, Zhou（2008）の Isolation Forest です。平均経路長の正規化は c(n) を使い、式は自前で書いています。
- 各木は、点群から重複なしで選んだ部分標本で作ります。分割は、点の座標がある次元で、その次元の最小値より大きく最大値以下の一様乱数の値で行います。
- 高さの上限は ceil(log2(部分標本数)) です。
- 乱数は `random.Random(seed)` で固定します。同じ seed と同じ点群なら、結果は同じになります。

## 引数の規則

- `points` は同じ次元の数値の `list` か `tuple` です。`str` などは `TypeError` になります。
- 次元の不一致は `ValueError` です。次元が 0 の点も `ValueError` です。
- `NaN` と無限大は `ValueError` です。
- `bool` は数値として扱わず、`TypeError` になります。
- `sample_size` は 2 以上の `int` です。点数より大きいときは、点数に切り詰めます。
- `n_trees` は 1 以上の `int` です。
- 空の点群を `anomaly_scores` に渡すと、空の `list` を返します。`fit` に渡すと `ValueError` になります。
- 点が 1 つだけのときは、正規化の値が 0 になるため、スコアは 0.5 になります。
- `fit` の前に `score` を呼ぶと `RuntimeError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_isolation_forest -p "test_*.py" -v
```
