# jp_lexical_diversity（Python）

日本語の文字列について、文字単位の語彙多様性の指標（語種率・Yule の K・Simpson の D）を計算する Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。

このライブラリは **総合点は出しません**。3 つの指標を並べて見るための処理だけを提供します。どの指標を重視するかは利用する側が決めてください。

設計は [jp-lexical-diversity.md](../../../docs/libraries/jp-lexical-diversity.md) を参照してください。

## 導入

このフォルダの `jp_lexical_diversity` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_lexical_diversity import type_token_ratio, yule_k, simpson_d
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_lexical_diversity import type_token_ratio, yule_k, simpson_d

type_token_ratio("あいうえお")  # 1.0
type_token_ratio("あああ")      # 1/3
yule_k("あいうえお")            # 0.0
simpson_d("あいあい")           # 2/3
```

| 関数 | 日本語の別名 | 値の見方 |
| --- | --- | --- |
| `type_token_ratio(text)` | `語種率` | 異なる文字数を全文字数で割った値（0.0〜1.0）。大きいほど多様 |
| `yule_k(text)` | `ユール_K` | Yule の K（1944）。小さいほど多様 |
| `simpson_d(text)` | `シンプソン_D` | Simpson の多様度 D（1949）。大きいほど多様 |

## 数え方

- 単位は Unicode のコードポイント（1 文字）です。
- 空白（半角・全角の空白、改行、タブなど）は数えません。

## 入力と戻り値

- 入力は `str` です。`str` 以外（`bytes` を含む）は `TypeError` になります。
- 空白を除いた文字数が 0 のとき（空文字、空白だけの文字列）は、3 つの関数とも `0.0` を返します。`ValueError` にはしません。
- 文字数が 1 のとき、`simpson_d` は分母が 0 になるため `0.0` を返します。

## 式

- 語種率: 異なる文字数 / 全文字数
- Yule の K: K = 10^4 × (Σ f_i^2 - N) / N^2（f_i は各文字の出現回数、N は全文字数）
- Simpson の D: D = 1 - Σ n_i(n_i - 1) / (N(N - 1))（n_i は各文字の出現回数、N は全文字数）

## テスト

標準ライブラリの unittest で実行します。

```
python3 -I -m unittest discover -s Python/original/jp_lexical_diversity -p "test_*.py" -v
```
