# jp_cliffs_delta

二つの標本の大小関係を表す Cliff の delta（効果量）を求める Python のライブラリです。標準ライブラリだけで動きます。

## 使い方

```python
from jp_cliffs_delta import cliffs_delta

cliffs_delta([1, 2, 3], [2, 4])  # -0.5
```

日本語の別名も使えます。

```python
from 日本語 import クリフのデルタ

クリフのデルタ([5], [1, 2, 5, 7])  # 0.25
```

## 計算式

δ = (#(x_i > y_j) − #(x_i < y_j)) / (n·m)

全組 (x_i, y_j) を比べ、整数で数えてから n·m で割ります。結果は −1.0 から 1.0 の範囲です。同じ値の組は寄与 0 です。

## 入力の規則

- x と y は空でない数値の列です（リストやタプルなど）。
- 空の列、nan、inf は `ValueError` になります。
- bool（`True` や `False`）は数値として扱わず、`TypeError` になります。
- 文字列や数値そのものなど、数値の列でない入力も `TypeError` になります。

## 計算量

全組を比べるため O(n·m) です。大きな入力の高速化は行っていません。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_cliffs_delta -p "test_*.py" -v
```

## 関連資料

- 設計書: `docs/libraries/jp-cliffs-delta.md`
