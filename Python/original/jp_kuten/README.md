# jp_kuten

JIS X 0208 の区点コード（区・点）と Unicode の 1 文字を相互に変換する Python ライブラリです。変換は Python 標準の ISO-2022-JP 符号化だけで行い、変換表は持ちません。

設計の正本は [docs/libraries/jp-kuten.md](../../../docs/libraries/jp-kuten.md) です。

## 使い方

```python
import jp_kuten

jp_kuten.kuten_to_char(4, 2)     # "あ"
jp_kuten.char_to_kuten("あ")     # (4, 2)
jp_kuten.is_jis_x0208("漢")      # True
jp_kuten.is_jis_x0208("😀")      # False
```

日本語の名前でも使えます。

```python
from 日本語 import 区点から文字, 文字から区点, JIS_X_0208_判定

区点から文字(4, 2)         # "あ"
文字から区点("あ")         # (4, 2)
JIS_X_0208_判定("漢")      # True
```

`日本語.py` の関数は英語名と同じ関数オブジェクトです。`JIS X 0208 判定` は空白を含み識別子にできないため、`JIS_X_0208_判定` という名前で公開しています。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `kuten_to_char(ku, ten)` | `区点から文字` | 区（1〜94）と点（1〜94）から 1 文字を返す |
| `char_to_kuten(ch)` | `文字から区点` | 1 文字を `(区, 点)` の tuple にする |
| `is_jis_x0208(ch)` | `JIS_X_0208_判定` | 1 文字が JIS X 0208 にあるかを bool で返す |

## 例外

- 区と点は `int` で、1 以上 94 以下です。範囲外は `ValueError`、型違い（`bool` を含む）は `TypeError` です。
- 文字は 1 文字の `str` です。空文字や 2 文字以上は `ValueError`、`str` 以外は `TypeError` です。
- JIS X 0208 に無い文字（絵文字、半角カナ、ASCII など）は `char_to_kuten` で `ValueError` になります。`is_jis_x0208` は `False` を返します。
- JIS X 0208 に割り当てのない区点（例: (9, 1)）は `kuten_to_char` で `ValueError` になります。

## ファイル

- `jp_kuten.py`: 本体の 3 関数です。
- `日本語.py`: 日本語名の別名です。
- `__init__.py`: 英語名を再公開します。
- `test_jp_kuten.py`: unittest のテストです。

## テスト

標準ライブラリだけで実行できます。

```sh
python3 -I -m unittest discover -s Python/original/jp_kuten -p "test_*.py" -v
```

テストは、「あ」の区点、漢字の区点、全 94×94 の区点の往復（有効な区点は 6879 件）、絵文字などの `ValueError`、範囲外・型違い・`bool` の例外を確かめます。
