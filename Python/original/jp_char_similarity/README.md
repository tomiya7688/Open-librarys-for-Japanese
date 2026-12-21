# jp_char_similarity（Python）

2 つの日本語文字列の文字 2-gram（隣接する 2 文字の組）の集合から、Dice 係数で類似度を求める Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。形態素解析は使いません。

設計は [jp-char-similarity.md](../../../docs/libraries/jp-char-similarity.md) を参照してください。

## 導入

このフォルダの `jp_char_similarity` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_char_similarity import bigrams, dice_similarity
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
from 日本語 import 文字二字列, 類似度
```

`日本語` モジュールは、同じ関数オブジェクトに日本語名を付けただけです。`jp_char_similarity` を同じフォルダに置いてください。

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bigrams(text)` | `文字二字列` | 文字列の 2-gram の集合（frozenset）を返す |
| `dice_similarity(a, b)` | `類似度` | 2 つの文字列の Dice 係数（0.0〜1.0）を返す |

## 使い方

```python
from jp_char_similarity import bigrams, dice_similarity

bigrams("日本語")                    # frozenset({'日本', '本語'})
dice_similarity("日本語", "日本語学")  # 0.8
dice_similarity("日本語", "日本語")    # 1.0
dice_similarity("日本語", "英語")      # 0.0
```

「日本語」と「日本語学」は、2-gram の集合が `{日本, 本語}` と `{日本, 本語, 語学}` です。共通は 2 個なので、Dice 係数は 2 × 2 / (2 + 3) = 0.8 になります。

## 規則

- 入力は str です。str 以外は `TypeError` になります。
- 1 文字以下の文字列は 2-gram が無いため、両方が空なら 1.0、片方だけが空なら 0.0 を返します。
- 大文字と小文字、全角と半角は区別します。正規化はしません。
- 戻り値は float です。
- `dice_similarity(a, b)` と `dice_similarity(b, a)` は同じ値になります。

## テスト

標準ライブラリの unittest で実行します。

```
python3 -I -m unittest discover -s Python/original/jp_char_similarity -p "test_*.py" -v
```
