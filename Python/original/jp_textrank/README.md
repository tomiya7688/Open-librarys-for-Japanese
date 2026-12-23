# jp_textrank

分かち書きのない日本語の文章を、文字 n-gram を節点にした TextRank で順位づけするライブラリです。形態素解析や辞書は使わず、標準ライブラリだけで動きます。

設計の正本は `docs/libraries/jp-textrank.md` です。

## 使い方

```python
from jp_textrank import rank_ngrams, top_keywords

text = "東京都庁の東京都知事と都議会の議会事務局"
rank_ngrams(text)        # [(n-gram, スコア), ...] の高い順（list[tuple[str, float]]）
top_keywords(text, k=5)  # 上位 5 件の n-gram（list[str]）
```

日本語の名前でも使えます。

```python
import 日本語

日本語.文字n_gram順位(text)
日本語.上位_キーワード(text, k=5)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `rank_ngrams(text, n=2, window=3, damping=0.85, iterations=50)` | `文字n_gram順位` | 重要度の高い順の `(n-gram, スコア)` の列を返す |
| `top_keywords(text, k=5, n=2, window=3)` | `上位_キーワード` | 上位 `k` 件の n-gram を返す |

## 計算の方針

- 節点は、文字列から切り出した n-gram です。同じ n-gram は 1 つの節点にまとめます。
- 辺は、窓の中の共起です。連続する `window` 個の n-gram の中のすべての組を結びます。同じ n-gram どうしは結びません。
- 辺は無向で、重みは付けません。
- スコアは `(1 - damping) + damping × Σ（隣接節点のスコア ÷ 隣接節点の次数）` を、初期値 1.0 から `iterations` 回繰り返して求めます。収束判定は入れていません。
- 式と手順は Mihalcea と Tarau『TextRank: Bringing Order into Texts』（2004）の説明から、自前で書いています。
- 同点のときは、n-gram の辞書順に並べます。同じ入力なら、毎回同じ順位になります。

## 引数の規則

- `text` は `str` です。違う型は `TypeError` になります。
- `damping` は 0 以上 1 以下です。範囲外は `ValueError` になります。
- `window`・`iterations`・`n` は 1 以上です。1 未満は `ValueError` になります。
- `top_keywords` の `k` は 0 以上です。負の値は `ValueError` になります。
- 空文字や、`n` 文字に満たない文字列は、空の list を返します。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_textrank -p "test_*.py" -v
```
