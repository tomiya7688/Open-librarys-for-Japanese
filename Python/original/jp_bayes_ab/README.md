# jp_bayes_ab（Python）

二つの割合の差を、ベータ分布の事後分布で比較する Python のライブラリです。標準ライブラリ（random）のみを使います。

## 使い方

```python
from jp_bayes_ab import prob_b_better

p = prob_b_better(a_success=10, a_trials=100, b_success=50, b_trials=100, samples=10000, seed=1)
print(p)  # B が A より良い確率（0 から 1 の float）
```

日本語の別名 `ベイズA_B比較` も使えます（`日本語.py` で定義）。

## 引数

| 引数 | 内容 |
| --- | --- |
| `a_success` | A の成功数（0 以上の int） |
| `a_trials` | A の試行数（1 以上の int） |
| `b_success` | B の成功数（0 以上の int） |
| `b_trials` | B の試行数（1 以上の int） |
| `samples` | 乱数を引く回数（1 以上の int） |
| `seed` | 乱数の種（int または None）。指定すると結果が再現できる |

## 計算の方法

- 事前分布は Beta(1,1)（一様分布）に固定しています。変更はできません。
- A と B のそれぞれについて、事後分布 Beta(1 + 成功数, 1 + 失敗数) から乱数を引きます。
- B の事後の値が A の事後の値より大きかった割合を返します。
- この値はモンテカルロによる近似です。`samples` を増やすほど誤差は小さくなりますが、完全な厳密値ではありません。

## エラーと型

- 成功数が試行数を超える、試行数が 0 以下、成功数が負、`samples` が 0 以下の場合は `ValueError` を送出します。
- `bool` や型が違う値を渡すと `TypeError` を送出します。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_bayes_ab -p "test_*.py" -v
```
