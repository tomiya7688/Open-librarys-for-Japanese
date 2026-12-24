# jp_mrr（Python）

## 要約

各問い合わせで最初に正解が現れた順位の逆数の平均（MRR, Mean Reciprocal Rank）を求める、標準ライブラリだけの Python ライブラリです。

## 使い方

```python
from jp_mrr import mean_reciprocal_rank

# 問い合わせ 1 は 2 位、問い合わせ 2 は 1 位、問い合わせ 3 は正解無し
score = mean_reciprocal_rank([
    [False, True, False],
    [True],
    [False, False],
])
print(score)  # 0.5
```

日本語の別名も使えます。

```python
from 日本語 import 平均逆順位

平均逆順位([[True], [False, True]])  # 0.75
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `mean_reciprocal_rank(ranked_lists)` | `平均逆順位` | 各問い合わせの正解フラグ列の列から MRR を返す |

## 入力と戻り値

- `ranked_lists` は、問い合わせごとの正解フラグ列（正解なら `True`）の列です。
- 各問い合わせの最初の `True` の 1 始まりの順位 `r` の逆数 `1/r` を求め、全問い合わせの平均を返します。
- 正解が 1 つもない問い合わせは逆順位 0 として平均に含めます。
- 戻り値は `float` です。

## エラー

| 例外 | 条件 |
| --- | --- |
| `ValueError` | 外側の列が空 |
| `TypeError` | 要素が `bool` でも `int` でもない、または列として反復できない |

## 例

- 全問で 1 位なら `1.0` になります。
- `[[False, False, True], [True, False], [False, False]]` は `(1/3 + 1 + 0) / 3 = 4/9` になります。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_mrr -p "test_*.py" -v
```

## 出典

- Voorhees（1999）の TREC の評価指標（Reciprocal Rank）の定義に基づきます。
- 設計の詳細は `docs/libraries/jp-mrr.md` を参照してください。
