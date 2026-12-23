# jp_entropy_rate

日本語の文字列に、条件付きエントロピーからエントロピー率（1 文字あたりの情報量の推定）を求めるライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-entropy-rate.md` です。

## 使い方

```python
from jp_entropy_rate import conditional_entropy, entropy_rate

entropy_rate("あああああ", order=2)     # 0 に近い値
entropy_rate("abcdefgh", order=1)      # 3.0（8 種類が一様に出現）
conditional_entropy("aabb", 2)         # log2(3) - 1
```

日本語の名前でも使えます。

```python
import 日本語

日本語.エントロピー率("東京東京", order=1)   # 1.0
日本語.条件付きエントロピー("aabb", 2)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `entropy_rate(text, order=2)` | `エントロピー率` | order 次の条件付きエントロピーから求めたエントロピー率（ビット） |
| `conditional_entropy(text, order)` | `条件付きエントロピー` | order 次の条件付きエントロピー H(X_n \| 直前 order-1 文字)（ビット） |

## 計算の方針

- 対数の底は 2 で、単位はビットです。
- `order` 文字の n-gram のエントロピーから、`order - 1` 文字の n-gram のエントロピーを引いた差分を、条件付きエントロピーの推定にします。`order` が 1 のときは、文字の出現分布のエントロピーです。
- 式は Shannon（1948）『A Mathematical Theory of Communication』の条件付きエントロピーの説明から自前で書いています。
- 有限の文字列では差分がわずかに負になることがあるため、結果は 0.0 以上に丸めます。

## 規則と例外

- 空文字は `0.0` を返します。
- `order` が 1 未満のときは `ValueError` です。
- `order` が `int` でないとき（`bool` を含む）は `TypeError` です。
- `text` が `str` でないとき、`TypeError` です。
- `text` の長さが `order` 未満のときは `ValueError` です。
