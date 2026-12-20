# jp_address_normalize（Python）

日本の住所の番地表記を統一する Python のライブラリです。全角の数字を半角にし、ハイフン類を半角の `-` に揃えます。また、末尾の番地部分を（丁目・番地・号）の 3 つに分けます。外部依存はなく、標準ライブラリの `re` などだけを使います。

**住所の実在は確かめません。** 存在する住所かどうかは判定せず、表記の揺れを減らす整形だけを行います。

設計は [jp-address-normalize.md](../../../docs/libraries/jp-address-normalize.md) を参照してください。

## 導入

このフォルダの `jp_address_normalize` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_address_normalize import normalize_address, split_block_number
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_address_normalize import normalize_address, split_block_number

normalize_address("東京都１２３番地")       # "東京都123番地"（全角の数字を半角にする）
normalize_address("１－２ー３")             # "1-2-3"（ハイフン類を半角の - にする）
split_block_number("1丁目2番3号")           # ("1", "2", "3")
split_block_number("2番3号")                # (None, "2", "3")（丁目が無い）
split_block_number("１丁目２番３号")         # ("1", "2", "3")（全角も受け付ける）
split_block_number("1-2-3")                 # ("1", "2", "3")（丁目-番地-号の形）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.住所整形("１丁目２番３号")    # normalize_address と同じ
日本語.番地分解("1丁目2番3号")      # split_block_number と同じ
```

## 引数と戻り値

| 関数 | 引数 | 戻り値 |
| --- | --- | --- |
| `normalize_address(text)` | `text`: 住所の文字列（`str`） | 表記を統一した `str` |
| `split_block_number(text)` | `text`: 末尾に番地を含む住所の文字列（`str`） | `(丁目, 番地, 号)` のタプル。丁目・号が無ければ `None` |

`split_block_number` の丁目・番地・号は数字の文字列（例: `"1"`）です。

## 規則

- 入力は `str` だけを受け付けます。それ以外は `TypeError` になります。
- 全角の数字（０〜９）を半角の数字にします。
- 「－」「ー」「−」「―」「‐」などのハイフン類を半角の `-` にします。
- 「丁目」「番地」「番」「号」の語はそのまま残します。
- `split_block_number` は文字列の末尾の番地部分を読みます。番地は「番」または「番地」の付いた数字です。丁目と号は省略できます。
- 番地が読み取れない場合（数字が無い、「番」が無い等）は `ValueError` になります。
- 内部で `normalize_address` を通してから分けるため、全角の入力も受け付けます。

## 制限

- ハイフン類を `-` に統一するため、カタカナの長音「ー」も `-` になります（例: `"コーヒー"` は `"コ-ヒ-"`）。住所以外の文字列に使う場合は注意してください。
- 「丁目」「番」などを使わない `"1-2"` のような 2 つの数字の形は、丁目と号の区別ができないため `ValueError` になります。
- 空白や漢字の表記（「大字」「字」など）は変えません。住所の実在も確かめません。
