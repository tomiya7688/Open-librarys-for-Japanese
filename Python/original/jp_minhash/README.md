# jp_minhash

分かち書きのない日本語の文字列を、文字 2-gram の集合にして MinHash の署名を作り、Jaccard 類似度を推定するライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`hashlib`）だけで動きます。

設計の正本は `docs/libraries/jp-minhash.md` です。

## 使い方

```python
from jp_minhash import minhash_signature, estimate_jaccard, bigram_set

sig_a = minhash_signature("東京都庁")
sig_b = minhash_signature("東京都庁舎")
estimate_jaccard(sig_a, sig_b)   # 一致する割合（0.0 〜 1.0）
bigram_set("東京都")              # frozenset({"東京", "京都"})
```

日本語の名前でも使えます。

```python
import 日本語

日本語.署名("東京都庁")
日本語.ジャッカード推定(sig_a, sig_b)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `minhash_signature(text, num_perm=128, seed=0)` | `署名` | 並べ替え（ハッシュ関数）ごとの最小値の `list[int]` を返す |
| `estimate_jaccard(sig_a, sig_b)` | `ジャッカード推定` | 署名の一致する割合（0.0 〜 1.0）を返す |
| `bigram_set(text)` | なし | 文字 2-gram の `frozenset[str]` を返す（空白は除かない） |

## 計算の方針

- トークンは、隣接する 2 文字（文字 2-gram）です。同じ 2-gram は集合として 1 つに数えます。
- 式と手順は、Broder『On the resemblance and containment of documents』（1997）の MinHash の説明から自前で書いています。
- ハッシュは `hashlib.blake2b` を使い、seed を鍵、並べ替えの番号を salt にします。同じ入力と seed なら、いつも同じ署名になります。
- 2-gram が 0 個の文字列（1 文字以下）の署名は、全要素を最大値（2 の 64 乗から 1 を引いた値）にします。

## 引数の規則

- `text` は `str` です。違う型は `TypeError` になります。
- `num_perm` は 1 以上の `int` です。1 未満は `ValueError` になります。
- `seed` は 0 以上 2 の 64 乗未満の `int` です。範囲外は `ValueError` になります。
- `bool` は数値として扱わず、`TypeError` になります。
- `estimate_jaccard` の署名は、空でない `list` か `tuple` で、要素は `int` です。空や長さの違う署名は `ValueError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_minhash -p "test_*.py" -v
```
