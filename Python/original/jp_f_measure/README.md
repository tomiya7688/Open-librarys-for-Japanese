# jp_f_measure

正解ラベルと予測ラベルから、適合率・再現率・F 値を求める Python ライブラリです。標準ライブラリのみを使い、他のライブラリには依存しません。

## 概要

- 公開関数: `f_measure(truth, predicted, beta)`（日本語の別名: `F値`）
- 戻り値: `(適合率, 再現率, F値)` のタプル
- F 値: `F = (1 + β²) P R / (β² P + R)`（van Rijsbergen の定義）
- 設計書: [docs/libraries/jp-f-measure.md](../../../docs/libraries/jp-f-measure.md)

## 使い方

```python
from jp_f_measure import f_measure

precision, recall, f = f_measure([1, 1, 1, 0], [1, 0, 0, 1], 1)
# precision = 0.5, recall = 1/3, f = 0.4

precision, recall, f = f_measure([1, 1, 1, 0], [1, 0, 0, 1], 2)
# f = 5/14（beta = 2 では再現率を重く扱う）
```

日本語の別名を使う場合は次のように書きます。

```python
from jp_f_measure.日本語 import F値

print(F値([1, 0, 1], [1, 0, 1], 1))  # (1.0, 1.0, 1.0)
```

## 引数

| 引数 | 内容 |
| --- | --- |
| `truth` | 正解ラベルの列。各要素は `0` か `1` の `int` |
| `predicted` | 予測ラベルの列。`truth` と同じ長さ |
| `beta` | 重み。0 より大きい有限の実数。`1` なら適合率と再現率を同じ重みで扱う |

## 規則

- ラベルは `int` の `0` か `1` だけを受け付けます。
- `beta` は 0 より大きい有限の実数です。
- 分母が 0 になる適合率・再現率・F 値は `0.0` にします。
- 戻り値の要素は、すべて `float` です。

## 例外

| 例外 | 条件 |
| --- | --- |
| `TypeError` | `beta` が実数でない（`bool` を含む）。ラベルが `int` でない（`bool` を含む） |
| `ValueError` | `beta` が 0 以下、または `nan` や無限大。ラベルが 0 でも 1 でもない。`truth` と `predicted` の長さが違う |

## テスト

```sh
python3 -I -m unittest discover -s Python/original/jp_f_measure -p "test_*.py" -v
```

手計算の例、`beta = 1` の調和平均との一致、分母が 0 の場合、不正な入力の例外を確認します。
