# jp_heaps_fit

文字列の語彙の増え方を Heaps の法則 V(n) = K n^β に当てはめ、K と β を推定するライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`）だけで動きます。

設計の正本は `docs/libraries/jp-heaps-fit.md` です。

## 使い方

```python
from jp_heaps_fit import heaps_fit, vocabulary_growth

vocabulary_growth("東京都庁")  # [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)] のように (文字数, 異なり文字数)
heaps_fit("東京都庁と大阪府庁")  # {"beta": 傾き, "k": 係数, "r2": 決定係数}
```

日本語の名前でも使えます。

```python
import 日本語

日本語.ヒープス当てはめ("東京都庁と大阪府庁")
日本語.語彙の増え方("東京都庁")
```

## 公開する関数

| 関数 | 日本語の別名 | 戻り値 | 役割 |
| --- | --- | --- | --- |
| `heaps_fit(text)` | `ヒープス当てはめ` | `dict`（キー `beta`・`k`・`r2`） | 両対数の最小二乗法で K と β を推定する |
| `vocabulary_growth(text)` | `語彙の増え方` | `list[tuple[int, int]]` | 文字数 n と異なり文字数 V(n) の列を返す |

## 計算の方針

- 単位は 1 文字です。文字を 1 つずつ増やしながら、異なり文字数を数えます。
- 当てはめは、`log V(n) = log K + β log n` の両対数の最小二乗法です。`n = 1` から文字列の長さまでの全点を使います。
- `k` は `exp(切片)`、`r2` は決定係数です。
- 式と手順は Heaps（1978）の手法の説明から自前で書いています。`jp_zipf_fit` には依存しません。

## 引数の規則

- `text` は `str` です。違う型は `TypeError` になります。
- 異なり文字数が 2 未満（空の文字列や 1 種類の文字の繰り返しを含む）のときは、`heaps_fit` が `ValueError` になります。
- `vocabulary_growth` は、空の文字列に対して空の `list` を返します。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_heaps_fit -p "test_*.py" -v
```
