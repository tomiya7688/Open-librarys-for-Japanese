# jp_isbn（Python）

ISBN（国際標準図書番号）の検査と、ISBN-10 と ISBN-13 の相互変換を行う小さなライブラリです。日本の出版物（接頭辞 978-4）かどうかも判定します。標準ライブラリのみを使います。

設計の正本は `docs/libraries/jp-isbn.md` です。

## 使い方

```python
from jp_isbn import (
    is_valid_isbn, isbn13_check_digit, to_isbn13, to_isbn10, is_japanese_isbn,
)

is_valid_isbn("4-87311-336-9")      # True（ISBN-10）
is_valid_isbn("978-4-87311-336-4")  # True（ISBN-13）
isbn13_check_digit("978030640615")  # 7
to_isbn13("0306406152")             # "9780306406157"
to_isbn10("9780306406157")          # "0306406152"
to_isbn10("9780804429573")          # "080442957X"（検査数字が X の場合）
is_japanese_isbn("9784873113364")   # True
```

日本語の別名も使えます（`日本語.py` に定義。英語名と同じ関数です）。

| 英語名 | 日本語の別名 |
| --- | --- |
| `is_valid_isbn` | `ISBN検査` |
| `isbn13_check_digit` | `ISBN13検査数字` |
| `to_isbn13` | `ISBN13化` |
| `to_isbn10` | `ISBN10化` |
| `is_japanese_isbn` | `日本のISBN` |

```python
import 日本語
日本語.ISBN検査("0306406152")  # True
```

## 関数

| 関数 | 戻り値 | 役割 |
| --- | --- | --- |
| `is_valid_isbn(text)` | `bool` | ISBN-10 または ISBN-13 として正しければ `True`。形式の誤りでは例外を投げず `False` |
| `isbn13_check_digit(first12)` | `int` | 先頭 12 桁から ISBN-13 の検査数字（0 から 9）を求める |
| `to_isbn13(isbn10)` | `str` | 正しい ISBN-10 を 978 で始まる ISBN-13（ハイフンなし、13 桁）に変換する |
| `to_isbn10(isbn13)` | `str` | 正しい ISBN-13 で 978 で始まるものを ISBN-10（ハイフンなし、検査数字が X の場合あり）に変換する |
| `is_japanese_isbn(text)` | `bool` | 正しい ISBN-13 で 978-4 で始まる場合だけ `True` |

## 入力の規則

- 入力は `str` です。それ以外は `TypeError` になります。
- ハイフン（-）と空白を取り除きます。
- 英字の `x` は `X` に直してから検査します。
- 数字は ASCII の 0 から 9 だけを数字として扱います（全角数字は数字とみなしません）。

## 検査の規則

- ISBN-10 は 9 桁の数字と検査数字（数字または X）です。先頭 9 桁に重み 10〜2 を掛けた和を 11 で割った余りを `r` とし、`(11 - r) % 11` が検査数字です。10 のときは X になります（余り 0 は検査数字 0、余り 1 は X）。
- ISBN-13 は 13 桁の数字です。先頭 12 桁に 1 と 3 を交互に掛けた和を `s` とし、検査数字は `(10 - s % 10) % 10` です。

## エラー

| 関数 | 例外 | 条件 |
| --- | --- | --- |
| すべて | `TypeError` | 入力が `str` でない |
| `isbn13_check_digit` | `ValueError` | 桁数が 12 でない、または数字以外を含む |
| `to_isbn13` | `ValueError` | 正しい ISBN-10 でない |
| `to_isbn10` | `ValueError` | 正しい ISBN-13 でない、または 979 で始まる |

`is_valid_isbn` と `is_japanese_isbn` は、形式が誤っていても例外を投げず `False` を返します。

## 判断の補足

- `is_japanese_isbn` は ISBN-13 だけを判定します。ISBN-10 は変換せず `False` になります。設計書に ISBN-10 の扱いが書かれていないため、ISBN-13 のみを対象としました。
- `isbn13_check_digit` もハイフンと空白を取り除いてから検査します（全入力の共通規則に合わせるため）。

## テスト

```bash
cd /home/user/Open-librarys-for-Japanese
python3 -I -m unittest discover -s Python/original/jp_isbn -p "test_*.py"
```
