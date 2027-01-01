# jp_sax

時系列を SAX（Symbolic Aggregate approXimation）で記号列に変換し、2 つの記号列の距離の下限を求めるライブラリです。標準ライブラリ（`math`・`bisect`・`statistics`）だけで動きます。

設計の正本は `docs/libraries/jp-sax.md` です。

## 使い方

```python
from jp_sax import sax_transform, sax_mindist

sax_transform([1, 2, 3, 4, 5, 6, 7, 8], 4, 4)   # 'abcd'
sax_mindist("ad", "da", 4, 8)                    # 元の長さ 8 の系列の距離の下限
```

日本語の名前でも使えます。

```python
import 日本語

日本語.記号化時系列([1, 2, 3, 4, 5, 6, 7, 8], 4, 4)
日本語.記号化時系列_距離下限("ad", "da", 4, 8)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `sax_transform(series, segments, alphabet_size)` | `記号化時系列` | 時系列を長さ `segments` の記号列（`str`）に変換する |
| `sax_mindist(word_a, word_b, alphabet_size, series_length)` | `記号化時系列_距離下限` | 2 つの記号列の距離の下限（`float`）を返す |

## 引数の規則

- `segments` は PAA の区分数で、1 以上、系列の長さ以下です。
- `alphabet_size` は記号の数（分割数）で、2 以上 10 以下です。記号は `a` から順に使います。
- `series` は `list` か `tuple` で、空でなく、要素は有限な数です。
- `sax_mindist` の `series_length` は元の系列の長さで、記号列の長さ以上です。2 つの記号列は同じ長さで、使える記号だけからなる必要があります。
- 型が違うとき（`bool` を含む）は `TypeError`、範囲外・空・NaN などは `ValueError` です。

## 計算の方針

- 系列は平均 0・母標準偏差 1 に正規化し、PAA で区分平均に縮約してから、正規分布の等確率分位点で記号化します。
- 区分の境界は `floor(i * n / segments)` で決めるため、長さが割り切れなくても区分の長さは最大 1 だけ違います。
- 標準偏差が 0 の系列（全要素が同じ値）は、値 0 が割り当てられる中央の記号（添字 `alphabet_size // 2`）を区分数だけ並べます。
- 距離の下限は `sqrt(series_length / 記号列の長さ) * sqrt(Σ cell²)` です。`cell` は、記号の差が 1 以下なら 0、それ以外は大きい方の境界から小さい方の境界を引いた値です。
- 境界の値は `statistics.NormalDist().inv_cdf` で求めます。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_sax -p "test_*.py" -v
```
