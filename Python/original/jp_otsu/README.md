# jp_otsu

数値の列を Otsu の方法で 2 つの群に分けるための閾値を求めるライブラリです。画素の明るさや文字の濃さのような一次元の値に使えます。標準ライブラリ（`bisect`・`math`）だけで動きます。

設計の正本は `docs/libraries/jp-otsu.md` です。

## 使い方

```python
from jp_otsu import otsu_threshold, split_by_otsu

values = [0, 0, 0, 10, 10, 10]
otsu_threshold(values)   # 閾値（float）。谷の中に入る
split_by_otsu(values)    # ([0, 0, 0], [10, 10, 10])
```

日本語の名前でも使えます。

```python
import 日本語

日本語.大津の閾値(values)
日本語.大津の分割(values)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `otsu_threshold(values, bins=256)` | `大津の閾値` | 群間分散が最大になる閾値（float）を返す |
| `split_by_otsu(values, bins=256)` | `大津の分割` | `(低群, 高群)` の 2 つの list を返す |

## 計算の方針

- 値の範囲（最小から最大まで）を `bins` 個の区間に等分し、ヒストグラムを作ります。
- 閾値は区間の右端の値です。最後の区間の右端は最大値になります。
- 境界ごとに低群と高群の群間分散を計算し、最大になる境界を選びます。同点のときは、小さい方の境界を選びます。
- 式は大津展之（1979）の方法です。自前で書いています。
- 分割は、閾値以下の値を低群、閾値を超える値を高群とします。元の順序を保ちます。
- 全ての値が同じときは、その値を閾値として返します。

## 引数の規則

- `values` は `list` か `tuple` の数値の列です。要素は `int` か `float` です。
- 空の列、NaN や無限大を含む列は `ValueError` になります。
- `bool` は数値として扱わず、`TypeError` になります。
- `bins` は 2 以上の `int` です。2 未満は `ValueError`、`int` でない（`bool` を含む）ものは `TypeError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_otsu -p "test_*.py" -v
```
