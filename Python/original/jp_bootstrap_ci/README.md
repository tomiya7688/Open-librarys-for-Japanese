# jp_bootstrap_ci

## 要約

ブートストラップ法（パーセンタイル法）で統計量の信頼区間を求める Python ライブラリです。標準ライブラリのみを使います。

## 使い方

このディレクトリを `sys.path` に入れてから読み込みます。

```python
from jp_bootstrap_ci import bootstrap_ci
# 日本語の別名（同じ関数）
from 日本語 import ブートストラップ信頼区間

values = [2, 4, 4, 5, 7, 9]
lower, upper = bootstrap_ci(values, lambda xs: sum(xs) / len(xs), 1000, 0.95, 42)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bootstrap_ci(values, statistic, n_resamples, confidence, seed)` | `ブートストラップ信頼区間` | (下限, 上限) を返す。乱数は seed で再現可能 |

## 引数

- `values`: 1 以上の有限な数値（int または float）の列。
- `statistic`: 数値の列を受け取り数値を返す呼び出し可能なもの。
- `n_resamples`: 復元抽出の回数。1 以上の int。
- `confidence`: 信頼水準。0 より大きく 1 未満の float。
- `seed`: 乱数の種。int。同じ値なら同じ結果になります。

## 例外

- `ValueError`: values が空、n_resamples が 0 以下、confidence が 0 以下または 1 以上。
- `TypeError`: values が数値の列でない、n_resamples・seed が int でない、confidence が数値でない、statistic が呼び出し不可。

## 方法

1. seed から `random.Random` を作り、values から同じ大きさの復元抽出を n_resamples 回行います。
2. 各再標本に statistic を適用し、統計量の分布を作ります。
3. 分布を昇順に並べ、両側 `(1 - confidence) / 2` の位置を線形補間で求めます。端点は分布の最小値と最大値です。

## 出典

Efron（1979）のブートストラップ。パーセンタイル区間は一般的な定義どおりです。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_bootstrap_ci -p "test_*.py" -v
```
