# jp_text_entropy（Python）

日本語の文字列について、文字単位の Shannon エントロピー（bit）と、文字種の数で正規化した値を計算する Python のライブラリです。外部依存はなく、標準ライブラリだけを使います。対応する Python は 3.8 以上です。

設計は [jp-text-entropy.md](../../../docs/libraries/jp-text-entropy.md) を参照してください。

## 導入

このフォルダの `jp_text_entropy` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_text_entropy import shannon_entropy, normalized_entropy
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_text_entropy import shannon_entropy, normalized_entropy

shannon_entropy("")              # 0.0（空文字）
shannon_entropy("あああ")         # 0.0（同じ文字の繰り返し）
shannon_entropy("あいあい")       # 1.0（2 種類が 1:1）
shannon_entropy("あいうえ")       # 2.0（4 種類が等確率）
normalized_entropy("あいうえ")    # 1.0（0.0 以上 1.0 以下に正規化）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.文字エントロピー("あいうえ")    # shannon_entropy と同じ
日本語.正規化エントロピー("あいうえ")  # normalized_entropy と同じ
```

## 規則

- 入力は `str` です。`str` 以外（`bytes` を含む）は `TypeError` になります。
- 空文字は `0.0` を返します。`ValueError` にはしません。
- 文字は Unicode のコードポイント単位で数えます。空白も数えます。
- 種類が 1 つだけのときのエントロピーは `0.0` です。
- 正規化エントロピーは、Shannon エントロピーを `log2(種類数)` で割った値です。種類が 1 つだけのときは `0.0` です。

## テスト

標準ライブラリの `unittest` を使います。このフォルダで次のように実行します。

```
python3 -I -m unittest discover -s . -p "test_*.py" -v
```
