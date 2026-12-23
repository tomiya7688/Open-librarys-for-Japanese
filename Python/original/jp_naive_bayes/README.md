# jp_naive_bayes

分かち書きのない日本語の文章に、文字 n-gram の多項ナイーブベイズで、ラベルを付けるライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-naive-bayes.md` です。

## 使い方

```python
from jp_naive_bayes import NaiveBayes

model = NaiveBayes()             # n=2（2-gram）、alpha=1.0
model.fit(["東京都庁", "大阪城"], ["東京", "大阪"])
model.predict("東京駅")           # "東京"
```

日本語の名前でも使えます。

```python
import 日本語

モデル = 日本語.ナイーブベイズ()
モデル.fit(["東京都庁", "大阪城"], ["東京", "大阪"])
モデル.predict("東京駅")          # "東京"
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `NaiveBayes(n=2, alpha=1.0)` | `ナイーブベイズ` | 学習と分類を行うモデル |
| `NaiveBayes.fit(texts, labels)` | （メソッド） | 文章とラベルから、ラベルごとの n-gram の数を数える |
| `NaiveBayes.predict(text)` | （メソッド） | 最も確率の高いラベルを `str` で返す |

- 日本語の別名はクラスに付けています。`fit` と `predict` は、そのクラスのメソッドです。
- 再学習（`fit` の 2 回目以降）では、前回の学習結果を捨てて置き換えます。
- 同点のときは、ラベルの辞書順で先のものを返します。

## 計算の方針

- トークンは、隣接する n 文字（文字 n-gram）です。文章の中の出現数を数えます（多項モデル）。
- 事前確率は、ラベルごとの文書数の比です。
- 尤度は Laplace 平滑化（加算値 `alpha`）で求めます。分母は「ラベル内の総数 + alpha × 語彙数」です。
- 学習時に見ていない n-gram は無視します。
- 計算は対数確率で行い、0 除算を避けます。

## 例外

- `texts` と `labels` の長さが違う、または空の学習は `ValueError` です。
- `alpha` が 0 以下、有限でない（NaN・無限大）は `ValueError` です。
- `n` が 1 未満は `ValueError` です。
- 学習していないモデルの `predict` は `ValueError` です。
- 型が違う引数（`n` が整数でない、`texts` が list でない、要素が `str` でない など）は `TypeError` です。

## 出典

McCallum, A., & Nigam, K. (1998). "A Comparison of Event Models for Naive Bayes Text Classification" の多項モデルと Laplace 平滑化を、出典の説明から自前で実装しています。既存の実装のコードは読んでいません。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_naive_bayes -p "test_*.py" -v
```
