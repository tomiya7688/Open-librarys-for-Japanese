# jp_knn

k 近傍法（k-NN）で、点を最も近い既知の点のラベルの多数決により分類するライブラリです。距離計算と多数決は標準ライブラリ（`math`・`collections`）だけで書いています。

設計の正本は `docs/libraries/jp-knn.md` です。

## 使い方

```python
from jp_knn import KNNClassifier, predict_one

model = KNNClassifier(k=3).fit([[0, 0], [0, 1], [5, 5]], ["a", "a", "b"])
model.predict([[0.5, 0.5], [4.8, 5.1]])   # ["a", "b"]
predict_one(model, [4.8, 5.1])            # "b"
```

日本語の名前でも使えます。

```python
import 日本語

model = 日本語.k_近傍分類器(k=3).fit([[0, 0], [0, 1], [5, 5]], ["a", "a", "b"])
日本語.__dict__["1_点の予測"](model, [4.8, 5.1])  # "b"
```

`1_点の予測` は先頭が数字なので、属性として `日本語.1_点の予測` とは書けません。`getattr(日本語, "1_点の予測")` で取り出してください。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `KNNClassifier(k=3)` | `k_近傍分類器` | `fit(points, labels)` と `predict(points)` を持つ分類器 |
| `predict_one(model, point)` | `1_点の予測` | 1 点のラベルを返す |

## 規則

- `fit` は `points` と `labels` の長さが一致する必要があります。違反は `ValueError` です。
- `k` は 1 以上で、学習点数以下である必要があります。違反は `ValueError` です。`k` が int でない（bool を含む）場合は `TypeError` です。
- 距離はユークリッド距離です。点の次元は学習データどうしで揃え、予測する点も同じ次元である必要があります。
- 得票が同数のときは、同数のラベルのうち最も近い点のラベルを採用します。それでも決まらないときは、学習データの先頭に近い方（番号が小さい方）を採用します。
- `fit` の前の `predict` と `predict_one` は `RuntimeError` です。
- 成分の NaN と無限大、`bool` の成分は受け付けません（`ValueError` と `TypeError`）。

## 出典

Cover と Hart（1967）の k-NN です。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_knn -p "test_*.py" -v
```
