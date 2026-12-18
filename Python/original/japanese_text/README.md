# japanese_text（Python）

全角と半角の変換、ひらがなとカタカナの変換を行う Python のライブラリです。外部依存はなく、標準ライブラリだけで動きます。対応する Python は 3.8 以上です。

設計は [japanese-text.md](../../../docs/libraries/japanese-text.md) を参照してください。

## 導入

このフォルダの `japanese_text` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
import japanese_text as jt
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from japanese_text import (
    normalize_japanese,
    to_fullwidth_ascii,
    to_halfwidth_ascii,
    to_hiragana,
    to_katakana,
)

to_halfwidth_ascii("ＡＢＣ１２３！")   # "ABC123!"
to_fullwidth_ascii("ABC123!")          # "ＡＢＣ１２３！"
to_katakana("がぎぐ")                  # "ガギグ"
to_katakana("ｶﾞｷﾞ")                   # "ガギ"（半角カナは全角にしてから変換）
to_hiragana("カタカナ")                # "かたかな"
normalize_japanese("ひらがなＡＢＣ１２３")  # "ヒラガナABC123"
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.半角英数に変換("ＡＢＣ")    # "ABC"
日本語.全角英数に変換("ABC")       # "ＡＢＣ"
日本語.カタカナに変換("ひらがな")  # "ヒラガナ"
日本語.ひらがなに変換("カタカナ")  # "かたかな"
日本語.日本語を正規化("ひらがなＡＢＣ")  # "ヒラガナABC"
```

## 注意点

- 変換できない文字は、そのまま残します。漢字、記号、全角スペース（U+3000）は変換しません。
- 長音記号「ー」と中点「・」は、かなの変換の対象にしません。ただし、半角の長音記号（ｰ）は NFKC で全角の「ー」になります。
- 濁点・半濁点は、基本の文字と結合用の記号が続いた場合も、NFKC で 1 文字にそろえてから変換します。
- 半角カナの句読点（｡ ｢ ｣ ､ ･）は、区間に含めないため変わりません。
- 引数が文字列（str）でない場合は `TypeError` を送出します。
- 検索や照合の前処理に使うことを想定しています。元の表記を残す必要がある場合は、変換前の文字列を別に保存してください。
