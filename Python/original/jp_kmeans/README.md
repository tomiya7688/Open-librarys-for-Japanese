# jp_kmeans

分かち書きのない日本語の文書を、文字 n-gram の TF-IDF ベクトルにして、Lloyd 法の k-means で k 個のまとまりに分けるライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`random`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-kmeans.md` です。

## 使い方

```python
from jp_kmeans import kmeans, inertia

docs = [
    "東京都庁 東京駅 東京タワー",
    "東京駅 東京湾 東京都庁",
    "料理教室 料理レシピ 料理作り方",
    "料理作り方 料理教室 料理本",
]
labels = kmeans(docs, 2)          # [1, 1, 0, 0]（seed=0 のとき。クラスタ番号は 0 始まり）
inertia(docs, labels, 2)          # 各文書と所属中心との距離の二乗の和
```

日本語の名前でも使えます。

```python
import 日本語

日本語.クラスタ分け(docs, 2)
日本語.クラスタ内二乗和(docs, labels, 2)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `kmeans(documents, k, n=2, seed=0, max_iter=100)` | `クラスタ分け` | 文書ごとのクラスタ番号（0 始まり）を `list[int]` で返す |
| `inertia(documents, labels, k, n=2)` | `クラスタ内二乗和` | 各文書と所属中心の距離の二乗の和を `float` で返す |

- `kmeans` の初期の中心は k-means++ の確率的な選び方で決めます。乱数は `seed` から作るため、同じ `seed` と同じ入力なら同じ結果になります。
- `inertia` の中心は、渡された `labels` の所属の平均です。`kmeans` の結果を渡すと、クラスタ内の二乗誤差和になります。
- Lloyd 法は局所解に落ちることがあります（初期値によっては、話題が混ざった分け方で止まります）。`seed` を変えて実行し、`inertia` が最小の結果を選ぶと安定します。

## 計算の方針

- トークンは、隣接する `n` 文字（文字 n-gram）です。既定値は 2 です。
- TF は、文書内の n-gram の出現数を、文書内の n-gram の総数で割った値です。
- IDF は `ln((1 + N) / (1 + df)) + 1` です。N は文書数、df はその n-gram を含む文書数です。
- 各ベクトルは L2 ノルムで割って、長さを 1 にします。`n` 文字より短い文書は、零ベクトルになります。
- 語彙は昇順に並べ、ベクトルは語彙の長さの密な `list[float]` で持ちます。語彙が大きい入力では、時間と記憶を多く使います。
- 出典は Lloyd『Least squares quantization in PCM』（1982）の k-means です。初期値は k-means++ です。
- 割り当てが前回と同じになるか、`max_iter` に達すると終了します。
- 空クラスタが出た場合は、中心までの距離が最も大きい文書を、その空クラスタの中心にします。

## 引数の規則

- `documents` は `str` の `list` です。違う型は `TypeError` になります。
- `k`・`n`・`seed`・`max_iter` は `int` です。`bool` は `TypeError` になります。
- `k` は 1 以上、文書数以下です。`n` と `max_iter` は 1 以上です。範囲外は `ValueError` になります。
- `inertia` の `labels` は `documents` と同じ長さの `int` の `list` で、値は 0 以上 `k` 未満です。違う場合は `TypeError` か `ValueError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_kmeans -p "test_*.py" -v
```
