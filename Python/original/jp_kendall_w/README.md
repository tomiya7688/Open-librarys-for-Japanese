# jp_kendall_w

複数の評価者の順位の一致度を、ケンドールの一致係数 W で求める Python のライブラリです。標準ライブラリのみを使います。

## 使い方

```python
from jp_kendall_w import kendall_w

rankings = [
    [1, 2, 3],  # 評価者 1 の順位
    [1, 2, 3],  # 評価者 2 の順位
    [1, 3, 2],  # 評価者 3 の順位
]
kendall_w(rankings)  # 0.7777777777777778（7 / 9）
```

日本語の別名も使えます。

```python
from 日本語 import ケンドールのW

ケンドールのW([[1, 2, 3], [1, 2, 3]])  # 1.0
```

## 入力

- `rankings`: 評価者ごとの順位の列です。各要素は、対象の数 n と同じ長さの順位の列です。
- 評価者は 2 人以上、対象は 2 つ以上必要です。
- 順位は 1 始まりの整数で、1 以上 n 以下です。
- 同順位の補正は行いません。

## 戻り値

- W を `float` で返します。全員の順位が完全に一致すると `1.0` になります。

## 例外

- `TypeError`: `rankings` や各評価者の順位が list・tuple でない時。順位が bool や整数でない時。
- `ValueError`: 評価者が 2 人未満の時。対象が 2 つ未満の時。順位の長さが一致しない時。順位が 1 から n の範囲外の時。

## 計算式

評価者数を m、対象数を n、対象 i の順位和を R_i とします。

- 平均 R̄ = Σ R_i / n
- S = Σ (R_i − R̄)²
- W = 12S / (m²(n³ − n))

## テスト

```sh
python3 -I -m unittest discover -s Python/original/jp_kendall_w -p "test_*.py" -v
```

## 関連

- 設計書: `docs/libraries/jp-kendall-w.md`
