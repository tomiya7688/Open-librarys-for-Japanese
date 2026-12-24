# jp_dtw

動的時間伸縮（DTW）で、長さの違う二つの数値列の距離を求めるライブラリです。標準ライブラリの `math` だけで動きます。

設計の正本は `docs/libraries/jp-dtw.md` です。

## 使い方

```python
from jp_dtw import dtw_distance, dtw_path

dtw_distance([1, 2, 3], [1, 2, 2, 3])   # 0.0（要素を繰り返して伸ばした列は 0）
dtw_path([1, 3], [2])                   # (2.0, [(0, 0), (1, 0)])
```

日本語の名前でも使えます。

```python
import 日本語

日本語.DTW_距離([1, 2, 3], [1, 2, 2, 3])
日本語.対応経路([1, 3], [2])
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `dtw_distance(a, b, window=None)` | `DTW_距離` | 累積距離の最小値を `float` で返す |
| `dtw_path(a, b, window=None)` | `対応経路` | `(距離, 対応の組の list)` を返す |

- 対応の組は `(a の番号, b の番号)` の `tuple` で、番号は 0 から始まります。始点 `(0, 0)` から終点 `(n-1, m-1)` まで並びます。

## 計算の方針

- 局所距離は絶対値の差 `|a[i] - b[j]|` です。
- 式は Sakoe と Chiba（1978）の DTW です。式は自前で書いています。
- `window` は Sakoe-Chiba band の幅で、`|i - j| <= window` の組だけを使います。
- `window` が長さの差より小さいときは、長さの差まで広げます。終点に届くようにするためです。
- `dtw_path` の同点は、対角・上・左の順で先に採るものを選びます。

## 引数の規則

- `a` と `b` は数値の `list` か `tuple` です。空の列は `ValueError` です。
- 要素は `int` と `float` だけを受け付けます。`bool` と、それ以外の型は `TypeError` です。
- `NaN` と無限大は `ValueError` です。`float` にできないほど大きい `int` も `ValueError` です。
- 距離が `float` の範囲を超えるときは `ValueError` です。
- `window` は `None` か 0 以上の `int` です。`bool` と `float` は `TypeError`、負の数は `ValueError` です。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_dtw -p "test_*.py" -v
```
