# jp_email（Python）

メールアドレスの形式を簡易に検査し、前後の空白を除いてドメイン部を小文字にする Python のライブラリです。フォームの入力欄で、明らかに誤ったメールアドレスを早めに見つけるための検査です。外部依存はなく、標準ライブラリの `re` だけを使います。

**実在の確認はしません。** 形式が妥当でも、そのアドレスが存在するか、メールが届くかは分かりません。配送の確認が必要な場合は、別の手段（確認メールなど）を使ってください。

設計は [jp-email.md](../../../docs/libraries/jp-email.md) を参照してください。

## 導入

このフォルダの `jp_email` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_email import is_valid_email, normalize_email
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_email import is_valid_email, normalize_email

is_valid_email("user@example.com")          # True
is_valid_email("userexample.com")           # False（@ がない）
normalize_email("  User.Name@Example.COM ") # "User.Name@example.com"
normalize_email("user..x@example.com")      # ValueError（形式が不正）
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.メール検査("user@example.com")         # is_valid_email と同じ
日本語.メール整形("  User@EXAMPLE.com ")       # normalize_email と同じ
```

## 規則

- 入力は文字列（`str`）です。それ以外は `TypeError` になります。
- `@` は 1 つだけです。
- ローカル部（`@` より前）は、英数字と `.` `_` `-` `+` を使います。先頭と末尾に `.` を置けず、`..` のように `.` を連続させることもできません。
- ドメイン部は、英数字と `-` からなるラベルを `.` で区切った形式です。ラベルの先頭と末尾に `-` を置けません。
- ドメイン部の最後のラベルは、2 文字以上の英字だけです（`.com`・`.jp`・`.museum` など）。
- 全角の文字（`＠` や全角英字、全角の `.` など）と、空白（半角・全角・改行）を含むものは不正です。
- 文字は ASCII の範囲だけを対象にします。

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `is_valid_email(text)` | `メール検査` | 形式が妥当かを `True`・`False` で返す。前後の空白は除かないため、空白があれば `False` |
| `normalize_email(text)` | `メール整形` | 前後の空白を除き、ドメイン部だけを小文字にして返す。形式が不正なら `ValueError` |

`normalize_email` の補足は次のとおりです。

- 前後の空白は `str.strip()` で除きます。全角空白（U+3000）も前後にあれば除かれます。
- ローカル部は大文字と小文字を区別しうるため、変えません。
- 途中に空白があるものや、形式が不正なものは整形せず `ValueError` になります。

## 入力の扱い

| 入力 | `is_valid_email` | `normalize_email` |
| --- | --- | --- |
| 文字列以外（`None`・数値・`bytes` など） | `TypeError` | `TypeError` |
| 形式が正しい | `True` | 整形した文字列 |
| 形式が不正 | `False` | `ValueError` |

## 制限

- 形式の簡易検査です。RFC の全ての規則（長さの上限や、引用符で囲んだローカル部など）は扱いません。
- 実在の確認・配送の確認はしません。
- 国際化ドメイン（IDN）や、全角の文字を含むアドレスは不正として扱います。
