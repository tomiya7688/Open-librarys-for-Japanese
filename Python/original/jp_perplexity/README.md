# jp_perplexity

文字 n-gram の言語モデル（加算平滑化）を学習し、文章の perplexity（複雑さ）を計算する Python ライブラリです。
perplexity が小さいほど、モデルがその文章をよく当てはめられていることを示します。
文章の自然さや、学習文との近さを 1 つの数値で比べるときに使えます。

## 使い方

```python
from jp_perplexity import PerplexityModel

model = PerplexityModel(order=2, alpha=1.0)
model.fit("吾輩は猫である。名前はまだ無い。")
print(model.perplexity("吾輩は猫である。"))
```

日本語の名前でも使えます。

```python
from 日本語 import パープレキシティ_モデル

model = パープレキシティ_モデル(order=2, alpha=1.0)
model.学習("吾輩は猫である。名前はまだ無い。")
print(model.複雑さ("吾輩は猫である。"))
```

### 公開する名前

| 英語名 | 日本語の別名 | 役割 |
|---|---|---|
| `PerplexityModel(order=2, alpha=1.0)` | `パープレキシティ_モデル(order=2, alpha=1.0)` | 学習と評価を行うモデル |
| `PerplexityModel.fit(text)` | `学習(text)` | 学習する。呼ぶたびに前の学習内容を置き換える |
| `PerplexityModel.perplexity(text)` | `複雑さ(text)` | 評価文の perplexity を返す |

### 引数

- `order`: 文字 n-gram の次数です。1 以上の整数を指定します。
- `alpha`: 加算平滑化の係数です。0.0 より大きい有限の数を指定します。

## 注意点

- `order` が 0 以下、または `alpha` が 0.0 以下か有限でない場合は `ValueError` になります。
- `order` や `alpha`、`text` の型が違う場合は `TypeError` になります。`True` などの bool も数値とは扱わず、`TypeError` になります。
- `fit` を呼ぶ前に `perplexity` を呼ぶと `ValueError` になります。
- 空文字列を学習しても、評価しても `ValueError` になります。
- 学習文に無い文字は、語彙外の文字として扱います。未出現の文字 1 つ分の確率（`alpha / (文脈の合計 + alpha * 語彙の文字数)`）を与えます。
- 文頭の文脈が足りない部分は、文頭の記号で埋めて計算します。
- 学習データは文字単位で数えるため、長い文章ほど学習と評価に時間がかかります。
- 学習データの量が少ないと、ほとんどの文字が語彙外や未出現になり、perplexity が大きくなりやすくなります。
- perplexity の値は、同じ `order` と `alpha` で比べたときにだけ意味があります。

## テスト

リポジトリのルートで次を実行します。

```
python3 -I -m unittest discover -s Python/original/jp_perplexity -p "test_*.py" -v
```
