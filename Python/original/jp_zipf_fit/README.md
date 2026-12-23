# jp_zipf_fit（Python）

日本語の文字列について、文字の出現頻度の順位と頻度の関係を両対数の最小二乗法で当てはめ、Zipf の法則の傾きと決定係数を求める Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。

設計は [jp-zipf-fit.md](../../../docs/libraries/jp-zipf-fit.md) を参照してください。

## 導入

このフォルダの `jp_zipf_fit` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_zipf_fit import zipf_fit, rank_frequency
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_zipf_fit import zipf_fit, rank_frequency

rank_frequency("cbaa")            # [(1, 2), (2, 1), (3, 1)]（頻度の降順、同点はコードポイント順）
rank_frequency("")                # []（空文字）

result = zipf_fit("aab")          # 2 点は必ず直線に乗る
result["s"]                       # -1.0（傾き）
result["intercept"]               # log(2)（切片）
result["r2"]                      # 1.0（決定係数）

zipf_fit("aaaa")                  # ValueError（相異なる文字が 2 種類未満）
zipf_fit(b"abc")                  # TypeError（str 以外）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.ジップ当てはめ("aab")   # zipf_fit と同じ
日本語.順位頻度("cbaa")        # rank_frequency と同じ
```

## 規則

- 入力は str です。str 以外は `TypeError` になります。
- 単位は Unicode のコードポイントです。空白も数えます。
- 相異なる文字が 2 種類未満のときは、傾きが定まらないため `ValueError` になります。
- 頻度の同点は、文字のコードポイント順で順位を割り当てます。

## 結果の意味

- `s` は傾きです。`log 頻度` を `log 順位` に対して最小二乗で当てはめた直線の傾きで、理想的な Zipf の法則（頻度 ∝ 1 / 順位）なら約 -1 になります。
- `intercept` は切片です。
- `r2` は決定係数 `1 - SS_res / SS_tot` です。1.0 に近いほど直線によく当てはまります。
- 全文字の頻度が同じときは直線が水平になり、傾きは 0.0、決定係数は 1.0 とします。

## テスト

標準ライブラリの unittest で確かめます。

```bash
python3 -I -m unittest discover -s Python/original/jp_zipf_fit -p "test_*.py" -v
```
