# jp_bleu（Python）

翻訳などの候補文を参照文と比べて、BLEU スコアを計算する Python のライブラリです。標準ライブラリ（`math`・`collections`）のみを使い、他のライブラリには依存しません。

設計は [docs/libraries/jp-bleu.md](../../../docs/libraries/jp-bleu.md) を参照してください。

## 使い方

```python
from jp_bleu import bleu

candidate = ["a", "b", "c", "d"]
references = [["a", "b", "c", "e"]]
score = bleu(candidate, references, 2)  # 約 0.7071
```

日本語の別名 `BLEU` も使えます。

```python
from 日本語 import BLEU

score = BLEU(["a", "b"], [["a", "b"]], 2)  # 1.0
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bleu(candidate, references, max_n)` | `BLEU` | 候補（トークン列）と参照（複数）から 0 以上 1 以下の値を返す |

## 引数

- `candidate`: 候補のトークン列。空にはできません。
- `references`: 参照のトークン列のリスト。1 つ以上必要で、どれも空にはできません。
- `max_n`: 使う n-gram の最大長。1 以上の `int` です。`bool` は使えません。

## 計算の内容

1. n = 1 から `max_n` までの修正 n-gram 精度を求めます。分子は、候補の出現数を全参照での出現数の最大値で頭打ち（clipping）にした合計です。
2. 精度の幾何平均（対数の平均）を取ります。
3. 候補長 c と最も近い参照長 r から短さの罰則 `exp(1 - r/c)` を求め、掛けます（c > r のときは 1）。

## 例外

| 例外 | 条件 |
| --- | --- |
| `TypeError` | `max_n` が `int` でない、または `bool` である |
| `ValueError` | `max_n` が 1 未満である、候補が空である、参照が 1 つもない、または空の参照を含む |

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_bleu -p "test_*.py" -v
```
