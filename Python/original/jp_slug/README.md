# jp_slug（Python）

日本語を含むタイトルを、URL のパスに使えるスラッグ（英小文字・数字・ハイフン）にする Python のライブラリです。標準ライブラリだけを使います。

## 使い方

```python
from jp_slug import to_slug, is_slug

to_slug("Hello World")          # "hello-world"
to_slug("ＡＢＣ１２３")          # "abc123"
to_slug("Pythonでデータ分析")    # "python"
is_slug("hello-world")          # True
is_slug("Hello")                # False
```

日本語の別名も使えます。別名は英語名と同じ関数です。

```python
import 日本語

日本語.スラッグ化("Hello World")   # to_slug と同じ
日本語.スラッグ検査("hello-world")  # is_slug と同じ
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `to_slug(text)` | `スラッグ化` | タイトルを英小文字・数字・ハイフンの形にする |
| `is_slug(text)` | `スラッグ検査` | 形がスラッグとして正しいかを True・False で返す |

## 規則

`to_slug` は次の順に変換します。

1. NFKC で正規化し、全角の英数字を半角にします。
2. 英字を小文字にします。
3. ASCII の英数字（`a-z`・`0-9`）以外の並び（空白・記号・漢字・かななど）を、ハイフン 1 つにまとめます。
4. 先頭と末尾のハイフンを取り除きます。
5. 結果が空なら `ValueError` にします。

`is_slug` は、文字列が `^[a-z0-9]+(-[a-z0-9]+)*$` の形に全体で合い、かつ 80 文字以下のときだけ True を返します。

## 制限

- 漢字やかなは読みに変換しません。取り除かれます。たとえば「日本語」は英数字が残らないので `ValueError` になります。
- 長さの上限による切り詰めは行いません。`to_slug` の結果が 80 文字を超えることがあり、その場合 `is_slug` は False になります。
- 入力は `str` だけを受け付けます。それ以外は `TypeError` になります。
- 空文字列や、英数字を含まない入力も `ValueError` になります。

## エラー

| 例外 | 条件 |
| --- | --- |
| `TypeError` | 引数が `str` でない（`to_slug`・`is_slug` とも） |
| `ValueError` | `to_slug` で、英数字が 1 文字も残らない |

## ファイル

- `jp_slug.py`: 本体（`to_slug`・`is_slug`）
- `日本語.py`: 日本語の別名（`スラッグ化`・`スラッグ検査`）
- `__init__.py`: パッケージの公開関数
- `test_jp_slug.py`: 単体テスト（unittest）

テストは次のコマンドで実行します。

```
python3 -I -m unittest discover -s Python/original/jp_slug -p "test_*.py"
```
