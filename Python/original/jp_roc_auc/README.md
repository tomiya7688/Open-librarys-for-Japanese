# jp_roc_auc

二値分類のスコアから ROC 曲線下面積（AUC）を求める Python ライブラリです。標準ライブラリのみを使います。

## 使い方

```python
from jp_roc_auc import roc_auc

labels = [1, 0, 1, 0]
scores = [0.9, 0.8, 0.6, 0.4]
print(roc_auc(labels, scores))  # 0.75
```

日本語の名前でも使えます。

```python
from 日本語 import ROC曲線下面積

print(ROC曲線下面積([1, 0], [0.9, 0.1]))  # 1.0
```

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `roc_auc(labels, scores)` | `ROC曲線下面積` | ラベル（0/1）とスコアから AUC を返す。同点は 0.5 として数える |

## 引数と戻り値

- `labels`: 正解ラベルの列。要素は 0（陰性）か 1（陽性）。
- `scores`: 各例のスコアの列。大きいほど陽性らしいことを表す実数。
- 戻り値: 0.0 以上 1.0 以下の `float`。

AUC は、陽性のスコアが陰性のスコアより大きい組の割合に、同点の組の 0.5 を加えたものです。順位の和（同順位は平均順位）で計算します。

## エラー

次の場合は `ValueError` を送出します。

- `labels` と `scores` の長さが違う。
- 入力が空である。
- ラベルが 0 と 1 以外である。
- 陽性（1）または陰性（0）が一つも無い。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_roc_auc -p "test_*.py" -v
```
