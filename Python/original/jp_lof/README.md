# jp_lof

数値の点群から、近隣より密度が低い（孤立している）点を見つけるライブラリです。局所外れ値因子（LOF）を使います。標準ライブラリの `math` だけで動きます。

設計の正本は `docs/libraries/jp-lof.md` です。

## 使い方

```python
from jp_lof import local_outlier_factor, outlier_indices

points = [[0], [1], [2], [10]]
local_outlier_factor(points, k=1)        # 各点の LOF（list[float]）
outlier_indices(points, k=1)             # LOF が 1.5 を超える点の番号 [3]
```

日本語の名前でも使えます。

```python
import 日本語

日本語.局所外れ値因子(points, k=1)
日本語.外れ値の番号(points, k=1)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `local_outlier_factor(points, k=5)` | `局所外れ値因子` | 各点の LOF を `list[float]` で返す（1 付近が普通、大きいほど外れ値） |
| `outlier_indices(points, k=5, threshold=1.5)` | `外れ値の番号` | LOF が `threshold` を超える点の番号（0 始まり、昇順）を返す |

## 計算の方針

- 距離はユークリッド距離です。ライブラリの中で自前に計算します。
- 式は Breunig, Kriegel, Ng, Sander（2000）の LOF です。
- k 距離は、自分以外の点で k 番目に近い距離です。k 近傍は k 距離以下の点で、同じ距離の点は全て含めます。そのため、近傍が k 個を超えることがあります。
- 到達可能距離は `max(相手の k 距離, 距離)` です。局所密度は、近傍の到達可能距離の平均の逆数です。
- 同じ位置の点が多いと平均到達距離が 0 になります。その場合は平均到達距離を 1e-12 で下限し、有限の値を返します。
- 全ての点が同じ位置にあるときは、全ての LOF が 1.0 になります。

## 引数の規則

- `points` は、同じ次元の数値の `list` または `tuple` です。各点も `list` または `tuple` です。
- 次元が揃わない、または NaN や無限大を含むと `ValueError` になります。次元が 0 の点も `ValueError` です。
- `k` は 1 以上で、点の数より小さい必要があります。範囲外は `ValueError` になります。
- `threshold` は NaN にできません（`ValueError`）。無限大は有効で、外れ値は 0 件になります。
- `bool` は数値として扱わず、`TypeError` になります。型が仕様と違うと `TypeError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_lof -p "test_*.py" -v
```
