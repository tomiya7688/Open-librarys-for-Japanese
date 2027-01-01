# jp_nmf

非負値行列因子分解（NMF）を、Lee と Seung（2001）の乗法更新則で求めるライブラリです。行列は行の `list` の `list` で与えます。標準ライブラリ（`math`・`random`）だけで動きます。

設計の正本は `docs/libraries/jp-nmf.md` です。

## 使い方

```python
from jp_nmf import nmf_factorize, nmf_error

V = [[1.0, 2.0, 3.0], [2.0, 4.0, 6.0]]
W, H = nmf_factorize(V, 1, max_iter=500, seed=0)  # V ≈ W H
nmf_error(V, W, H)                                # ||V - W H||_F
```

日本語の名前でも使えます。

```python
import 日本語

日本語.非負値行列因子分解(V, 1, max_iter=500, seed=0)
日本語.非負値行列因子分解_誤差(V, W, H)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `nmf_factorize(matrix, components, max_iter=200, seed=0)` | `非負値行列因子分解` | 行列 V を基底 W（m × k）と係数 H（k × n）に分解し、`(W, H)` を返す |
| `nmf_error(matrix, W, H)` | `非負値行列因子分解_誤差` | `||V - W H||_F`（Frobenius ノルム）を返す |

## 引数の規則

- `matrix` は空でない矩形の行列です。要素は数値（`bool` は不可）で、NaN・無限大は `ValueError` です。
- 分解の入力に負の値があれば `ValueError` です。
- `components`（成分数）は 1 以上で、`min(m, n)` 以下です。範囲外は `ValueError`、`bool` は `TypeError` です。
- `max_iter` は 1 以上の整数です。
- `seed` は整数です。同じ入力と seed なら、結果は毎回同じになります。

## 計算の方針

- 目的関数は Frobenius ノルムの二乗です。反復ごとに H を更新し、続けて W を更新します。
- 初期値は、seed から作る一様乱数（0.1〜1.0）です。0 から始めると乗法更新では動かないため、正の値から始めます。
- 分母には 1e-12 を足して、ゼロ除算を防ぎます。
- 反復を増やすと、誤差は単調に減ります（同じ入力と seed で確認できます）。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_nmf -p "test_*.py" -v
```
