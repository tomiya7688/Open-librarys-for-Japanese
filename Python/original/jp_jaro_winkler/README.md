# jp_jaro_winkler（Python）

Jaro 類似度と Jaro-Winkler 類似度を、文字単位で計算するライブラリです。外部の辞書や依存ライブラリは使いません。氏名や地名の表記ゆれ、誤字を比べるために使えます。

## 使い方

```python
from jp_jaro_winkler import jaro, jaro_winkler

jaro("MARTHA", "MARHTA")          # 約 0.9444
jaro_winkler("MARTHA", "MARHTA")  # 約 0.9611
jaro_winkler("田中", "田仲", prefix_scale=0.1)  # 約 0.7
```

日本語の名前でも使えます。

```python
import 日本語

日本語.ジャロ("山田太郎", "山田次郎")
日本語.ジャロ_ウィンクラー("山田太郎", "山田次郎")
```

`日本語.ジャロ` は `jaro`、`日本語.ジャロ_ウィンクラー` は `jaro_winkler` と同じ関数です。別名は識別子にできるよう、空白の代わりに `_` を使います。

## 関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `jaro(a, b)` | float | Jaro 類似度（0.0〜1.0） |
| `jaro_winkler(a, b, prefix_scale=0.1)` | float | 先頭の一致（最大 4 文字）で加点した類似度（0.0〜1.0） |

## 注意点

- 結果は 0.0 から 1.0 の間の値です。`1.0` は同一、`0.0` は一致する文字が無いことを表します。
- 両方が空文字なら `1.0`、片方だけ空文字なら `0.0` です。
- `prefix_scale` は 0.0 以上 0.25 以下にしてください。範囲外や NaN は `ValueError` になります。`prefix_scale=0.0` にすると `jaro` と同じ値になります。
- 引数が文字列でない場合や、`prefix_scale` が数値でない（`bool` を含む）場合は `TypeError` になります。
- 比較は Unicode の文字単位で行います。全角と半角、濁点の有無などは正規化しないため、そのまま比べると別の文字として扱われます。必要なら呼び出し側で正規化してください。
- 類似度は意味の同一性を保証しません。しきい値は用途に合わせて決めてください。
- 出典は Jaro (1989) と Winkler (1990) の定義です。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_jaro_winkler -p "test_*.py" -v
```
