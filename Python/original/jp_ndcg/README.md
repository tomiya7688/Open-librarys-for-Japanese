# jp_ndcg（Python）

検索結果の順位を、関連度の高い順に並べた理想の順位と比べる nDCG を求める Python のライブラリです。標準ライブラリ（`math`）のみを使い、他のライブラリには依存しません。

## 使い方

```python
from jp_ndcg import ndcg_at_k

score = ndcg_at_k([3, 2, 3, 0, 1, 2], 6)  # 約 0.9608
```

日本語の別名 `nDCG` も使えます。

```python
from 日本語 import nDCG

score = nDCG([0, 1], 2)  # 1 / log2(3) ≒ 0.6309
```

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `ndcg_at_k(relevances, k)` | `nDCG` | 関連度の列（順位順）と打ち切り位置 k から nDCG を返す |

### 引数

- `relevances`: 関連度の列（順位順）。0 以上の有限の実数。空は不可。
- `k`: 打ち切り位置。1 以上の int。k が列長を超える場合は列全体で計算します。

### 戻り値

0.0 以上 1.0 以下の float です。理想順位の DCG が 0（全部 0）の場合は 0.0 を返します。

### 計算式

- DCG = Σ rel_i / log2(i + 1)（i は 1 始まり、k まで）
- nDCG = DCG / 理想 DCG（関連度を降順に並べ替えた列の DCG）

### 例外

| 例外 | 条件 |
| --- | --- |
| `ValueError` | relevances が空、負または非有限の値を含む、k が 1 未満 |
| `TypeError` | relevances が数値の列でない、要素が実数でない（bool を含む）、k が int でない（bool を含む） |

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_ndcg -p "test_*.py" -v
```

## 出典

Järvelin と Kekäläinen（2002）の DCG と nDCG の定義（対数の割引）に基づきます。
