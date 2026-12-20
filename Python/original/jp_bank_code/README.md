# jp_bank_code（Python）

全国銀行協会の金融機関コード（4 桁）と支店コード（3 桁）の形式を検査し、表記を整える Python のライブラリです。金融機関の一覧（マスタ）は持たず、形式の判定だけを行います。外部依存はなく、標準ライブラリだけを使います。

設計は [jp-bank-code.md](../../../docs/libraries/jp-bank-code.md) を参照してください。

## 導入

このフォルダの `jp_bank_code` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_bank_code import normalize_bank_code, normalize_branch_code
from jp_bank_code import is_valid_bank_code, is_valid_branch_code
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_bank_code import (
    normalize_bank_code, normalize_branch_code,
    is_valid_bank_code, is_valid_branch_code,
)

normalize_bank_code("０００１")      # "0001"（全角を半角に直す）
normalize_bank_code(" 0001 ")        # "0001"（前後の空白を取り除く）
normalize_branch_code("001")         # "001"（3 桁はそのまま）
normalize_bank_code("001")           # ValueError（4 桁ではない。0 埋めはしない）
is_valid_bank_code("0001")           # True
is_valid_branch_code("12")           # False（3 桁ではない）
```

関数は次のとおりです。

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `normalize_bank_code(code)` | `金融機関コード整形` | 4 桁の半角数字に整える。不正なら `ValueError` |
| `normalize_branch_code(code)` | `支店コード整形` | 3 桁の半角数字に整える。不正なら `ValueError` |
| `is_valid_bank_code(code)` | `金融機関コード検査` | 4 桁の数字なら `True`、それ以外は `False` |
| `is_valid_branch_code(code)` | `支店コード検査` | 3 桁の数字なら `True`、それ以外は `False` |

日本語の別名は次のとおりです。英語名と同じ関数オブジェクトです。

```python
import 日本語

日本語.金融機関コード整形("０００１")  # normalize_bank_code と同じ
日本語.支店コード整形("０１２")        # normalize_branch_code と同じ
日本語.金融機関コード検査("0001")      # is_valid_bank_code と同じ
日本語.支店コード検査("123")           # is_valid_branch_code と同じ
```

## 規則

- 入力は `str` です。それ以外は `TypeError` になります（`is_valid_*` も同じです）。
- 前後の空白を取り除き、全角の数字（０〜９）を半角に直してから検査します。
- 金融機関コードは数字 4 桁、支店コードは数字 3 桁です。
- 数字の判定は `'0'`〜`'9'` の範囲で行います。`str.isdecimal()` は他の文字体系の数字も通すため使いません。
- ハイフンや途中の空白は受け付けません（`"0-01"`・`"00 1"` は不正です）。
- 桁数を自動で 0 埋めしません（`"12"` は不正です）。
- 金融機関の名前や支店の存在は確かめません（マスタを持たないため）。

## 不正な入力

| 入力の例 | `normalize_*` | `is_valid_*` |
| --- | --- | --- |
| 型が違う（整数・`None`・bytes など） | `TypeError` | `TypeError` |
| 桁数が違う（`"001"`・`"12345"` など） | `ValueError` | `False` |
| 英字・途中の空白・ハイフン | `ValueError` | `False` |

`is_valid_*` は、形式の不正を例外ではなく `False` で返します。型の誤りは呼び出し側の誤りなので、`TypeError` のまま送出します。
