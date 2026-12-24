# jp_rank_correlation

スピアマンの順位相関係数とケンドールの τ-b を、標準ライブラリだけで計算する Python ライブラリです。

## 使い方

```python
from jp_rank_correlation import spearman, kendall_tau_b

x = [1, 2, 3, 4, 5]
y = [5, 6, 7, 8, 7]

spearman(x, y)      # 約 0.8208（同順位は平均順位にして計算）
kendall_tau_b(x, y) # 同順位を補正した τ-b
```

日本語の名前でも呼べます。

```python
from jp_rank_correlation.日本語 import スピアマン, ケンドール_タウ_B

スピアマン([1, 2, 3, 4], [2, 1, 4, 3])  # 0.6
```

## 関数

| 関数 | 日本語の別名 | 内容 |
| --- | --- | --- |
| `spearman(x, y)` | `スピアマン` | 平均順位にしたピアソンの相関係数を返す |
| `kendall_tau_b(x, y)` | `ケンドール_タウ_B` | 一致・不一致の組から τ-b を返す |

どちらも戻り値は `float` で、範囲は −1 以上 1 以下です。

## 注意

- 二つの列は同じ長さで、2 以上にしてください。違うと `ValueError` になります。
- 全要素が同じ列（分散 0）は `ValueError` になります。相関係数を定義できないためです。
- NaN や無限大を含む入力は `ValueError` になります。
- 同順位（同じ値）は両方の関数で扱えます。スピアマンは平均順位にし、τ-b は分母で同順位の組を補正します。
- `kendall_tau_b` は全組を比べるため、計算量は O(n²) です。大きな数列では時間がかかります。
- 値が単調な関係の強さを表すだけで、因果関係を示すものではありません。

## テスト

```sh
python3 -I -m unittest discover -s Python/original/jp_rank_correlation -p "test_*.py" -v
```

## 参考

- Spearman（1904）の順位相関
- Kendall（1938）の τ と τ-b の定義式
