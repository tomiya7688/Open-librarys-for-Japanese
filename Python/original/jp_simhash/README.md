# jp_simhash

分かち書きのない日本語の文章に、文字 n-gram の SimHash 指紋を付けて、ハミング距離で近い文章を判定するライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`hashlib`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-simhash.md` です。

## 使い方

```python
from jp_simhash import simhash, hamming_distance, is_near_duplicate

a = simhash("今日は晴れです")
b = simhash("晴れです今日は")
hamming_distance(a, b)        # 違うビットの数（int）
is_near_duplicate(a, b)       # 距離が 3 以下なら True
```

日本語の名前でも使えます。

```python
import 日本語

日本語.指紋("今日は晴れです")
日本語.ハミング距離(a, b)
日本語.近い重複か(a, b)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `simhash(text, n=2, bits=64)` | `指紋` | 文字 n-gram の重み付きビット和から指紋（int）を返す |
| `hamming_distance(a, b)` | `ハミング距離` | 2 つの指紋で違うビットの数（int）を返す |
| `is_near_duplicate(a, b, threshold=3)` | `近い重複か` | ハミング距離が閾値以下なら True を返す |

## 計算の方針

- 文字 n-gram は、隣接する n 文字です。既定は 2 文字です。
- 同じ n-gram は出現回数を重みとして加算します。
- 各 n-gram のハッシュの i ビット目が 1 なら重みを加え、0 なら重みを引きます。和が正のビットだけを 1 にして指紋にします。
- ハッシュは `hashlib.blake2b` の 8 バイトを使います。実行ごとに値が変わらないよう、組み込みの `hash()` は使いません。
- 式と手順は Charikar（2002）『Similarity Estimation Techniques from Rounding Algorithms』の SimHash の説明から自前で書いています。
- 空文字の指紋は 0 です。
- 文字列が n 文字より短いときは、文字列全体を 1 つの n-gram として扱います。そのため 1 文字の文章も 0 以外の指紋になります。

## 引数の規則

- `text` は `str` です。違う型は `TypeError` になります。
- `n` と `bits` は `int` です。`bool` は `TypeError` になります。
- `n` が 1 未満、または `bits` が 1 から 64 の範囲外のときは `ValueError` になります。
- `hamming_distance` の指紋は 0 以上 2^64 未満の `int` です。範囲外は `ValueError` になります。
- `is_near_duplicate` の `threshold` は 0 以上の `int` です。負の値は `ValueError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_simhash -p "test_*.py" -v
```
