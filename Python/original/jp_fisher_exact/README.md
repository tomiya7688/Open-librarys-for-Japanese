# jp_fisher_exact

2 行 2 列の分割表に対する Fisher の正確検定（両側）を行う Python ライブラリです。標準ライブラリのみを使います。

## 使い方

```python
from jp_fisher_exact import fisher_exact

odds_ratio, p_value = fisher_exact([[3, 1], [1, 3]])
# odds_ratio == 9.0, p_value は 34/70 (約 0.4857)

# 日本語の別名
from jp_fisher_exact import フィッシャーの正確検定
```

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `fisher_exact(table)` | `フィッシャーの正確検定` | 2x2 の表から (オッズ比, 両側 p 値) を返す |

- `table` は `[[a, b], [c, d]]` の形の非負整数です。
- オッズ比は `(a·d)/(b·c)` です。`b` または `c` が 0 のときは `float('inf')` を返します。
- 両側 p 値は、観測表の確率以下の確率の和です。計算は `fractions.Fraction` で行います。

## 例外

| 例外 | 条件 |
| --- | --- |
| `TypeError` | `table` や行が list・tuple でない、要素が int でない、または bool である |
| `ValueError` | 行数・列数が 2 でない、要素が負である、周辺度数に 0 がある |

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_fisher_exact -p "test_*.py" -v
```

設計の詳細は `docs/libraries/jp-fisher-exact.md` を参照してください。
