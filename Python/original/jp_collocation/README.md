# jp_collocation

文字 2-gram の連語（共起の強さ）を、PMI・カイ二乗・対数尤度比（G²）の 3 つの指標で測る Python ライブラリです。
外部の辞書や形態素解析は使わず、文字列の文字の並びだけから計算します。

## 使い方

```python
from jp_collocation import pmi, chi_square, log_likelihood, collocations

text = "abxabcx"
pmi(text, "a", "b")             # 2 文字の並び (a, b) の相互情報量（底 2）
chi_square(text, "a", "b")      # 2 × 2 分割表のカイ二乗値
log_likelihood(text, "a", "b")  # 対数尤度比 G²

# スコアの高い順の連語の一覧（既定は pmi、出現 2 回以上）
collocations(text)
collocations(text, measure="chi_square", min_count=1)
```

日本語の名前でも使えます。

```python
from 日本語 import 相互情報量, カイ二乗値, 対数尤度比, 連語

相互情報量("abxabcx", "a", "b")  # pmi と同じ関数です
連語("abxabcx")                  # collocations と同じ関数です
```

## 関数

| 関数 | 戻り値 | 内容 |
|---|---|---|
| `pmi(text, a, b)` | float | 点ごとの相互情報量（底 2） |
| `chi_square(text, a, b)` | float | 2 × 2 分割表のカイ二乗値 |
| `log_likelihood(text, a, b)` | float | 対数尤度比 G²（自然対数） |
| `collocations(text, measure="pmi", min_count=2)` | list of (str, float) | 2-gram の連語を、スコアの高い順に並べた一覧 |

## 注意点

- 2 文字の並びは文字単位で数えます。`text` は 2 文字以上の `str` が必要です。
- `a` と `b` は 1 文字ずつの `str` で指定します。
- `measure` は `"pmi"`・`"chi_square"`・`"log_likelihood"` のいずれかです。
- `min_count` は 1 以上の `int` です。`bool` は拒否します。
- 並びが一度も現れない場合、`pmi` は `-inf` を返します。`chi_square` と `log_likelihood` は、分割表の分母が 0 になる場合に 0.0 を返します。
- 同点の連語は、並びの辞書順で並べます。
- 出現回数が少ない並びは、PMI が大きく出やすい傾向があります。`min_count` で候補を絞ることを検討してください。
- 不正な型は `TypeError`、不正な値（文字数・measure の名前・min_count の範囲）は `ValueError` になります。

## 出典

- PMI: Church, K. W. and Hanks, P. (1990)
- カイ二乗: Manning, C. and Schütze, H. の 2 × 2 分割表
- 対数尤度比: Dunning, T. (1993)

式と手順は出典の手法の説明から自前で実装しています。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_collocation -p "test_*.py" -v
```
