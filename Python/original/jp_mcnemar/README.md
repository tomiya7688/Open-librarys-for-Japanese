# jp_mcnemar（Python）

## 概要

同じ対象に対する二つの二値分類器（または二つの手法）の正答・誤答の差を、対応のある二値データの McNemar 検定で調べるライブラリです。外部ライブラリには依存せず、標準ライブラリの `math` のみを使います。

## 使い方

```python
from jp_mcnemar import mcnemar_test

a_correct = [True, True, True, True, False]
b_correct = [False, False, False, False, False]

statistic, p_value = mcnemar_test(a_correct, b_correct, continuity=False)
print(statistic, p_value)  # 4.0 0.0455...
```

日本語の別名も使えます。

```python
from 日本語 import マクネマー検定

statistic, p_value = マクネマー検定([True, True], [False, False], True)
```

## 引数

| 引数 | 内容 |
| --- | --- |
| `a_correct` | 一つ目の手法の正解判定の列（`bool` のみ、1件以上） |
| `b_correct` | 二つ目の手法の正解判定の列（`a_correct` と同じ長さ、`bool` のみ） |
| `continuity` | `True` なら連続性補正を適用する。`False` なら補正しない（`bool` のみ） |

## 戻り値

`(統計量, p値)` のタプルです。両方とも `float` です。

- 統計量は `(|b - c| - 補正)^2 / (b + c)` です。`b` は「a が正解で b が不正解」の件数、`c` はその逆の件数です。補正は `continuity` が `True` なら 1、`False` なら 0 です。
- p 値は自由度 1 のカイ二乗分布の上側確率で、`erfc(sqrt(統計量 / 2))` で計算します。

## 特殊な場合

- `b + c` が 0 のとき（完全一致）は、統計量 `0.0`、p 値 `1.0` を返します。

## エラー

| 例外 | 条件 |
| --- | --- |
| `ValueError` | 二つの列の長さが違う、または空である |
| `TypeError` | 列の要素が `bool` 以外である、または `continuity` が `bool` ではない |

## テスト

```sh
python3 -I -m unittest discover -s Python/original/jp_mcnemar -p "test_*.py" -v
```

## 出典

- McNemar（1947）の検定統計量と連続性補正の定義に基づきます。実装は公開された式から自前で書いています。
