# jp_compression_ratio（Python）

圧縮後のサイズと元のサイズの比から、文字列の情報の多さ（複雑さ）を近似するライブラリです。
圧縮には標準ライブラリの `zlib` を使い、外部の辞書や形態素解析は使いません。

## 要約

- `compression_ratio(text, level=9)`: 圧縮率（圧縮後のバイト数 ÷ 元の UTF-8 バイト数）を返します。
- `normalized_compression_distance(a, b, level=9)`: 正規化圧縮距離（NCD）を返します。0.0 付近なら似ています。
- 日本語の別名として `圧縮率` と `正規化圧縮距離` があります（同じ関数オブジェクトです）。

## 使い方

ディレクトリ `Python/original/jp_compression_ratio` を Python のパスに置いて使います。

```python
from jp_compression_ratio import compression_ratio, normalized_compression_distance

# 同じ内容を繰り返す文字列は圧縮率が小さくなる
print(compression_ratio("あいうえお" * 100))

# 似た文章同士の NCD は、無関係な文章との NCD より小さくなる
print(normalized_compression_distance("吾輩は猫である。", "吾輩は犬である。"))
```

日本語の別名を使う場合は次のようにします。

```python
from 日本語 import 圧縮率, 正規化圧縮距離

print(圧縮率("こんにちは世界"))
```

## 関数

| 関数 | 戻り値 | 内容 |
|---|---|---|
| `compression_ratio(text, level=9)` | float | 圧縮後のバイト数 ÷ 元の UTF-8 バイト数 |
| `normalized_compression_distance(a, b, level=9)` | float | `(C(ab) - min(C(a), C(b))) / max(C(a), C(b))` |

`C(x)` は UTF-8 のバイト列を `zlib.compress` で圧縮したときのバイト数です。

## 注意点

- 空文字の圧縮率は 1.0 です（0除算を避けるための規則値）。
- 両方が空の NCD は 0.0 です。
- `level` は 0〜9 の整数です。範囲外は `ValueError`、整数以外（`True` を含む）は `TypeError` になります。
- `text`・`a`・`b` が文字列（str）でない場合は `TypeError` になります。
- UTF-8 にできないサロゲート文字を含む文字列は `ValueError`（`UnicodeEncodeError`）になります。
- 短い文字列では zlib のヘッダ分（数バイト）の影響が大きく、値の差が出にくくなります。比較は長めの文章で行うと安定します。
- NCD は `C(ab)` を使うため、`NCD(a, b)` と `NCD(b, a)` は厳密には一致しません（zlib の連結順に依存します）。
- 圧縮結果は zlib の版に依存する可能性があるため、値そのものを固定値として比べる用途には向きません。大小関係で使ってください。

## テスト

```bash
python3 -I -m unittest discover -s Python/original/jp_compression_ratio -p "test_*.py" -v
```
