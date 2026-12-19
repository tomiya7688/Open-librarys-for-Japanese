# jp_csv_encoding（Python）

日本語の CSV ファイルの文字コード（UTF-8、UTF-8 の BOM 付き、Shift_JIS 系＝CP932）を判定し、文字列や行のリストとして読み込む Python のライブラリです。外部依存はなく、標準ライブラリの `codecs`・`csv`・`os` だけで動きます。対応する Python は 3.8 以上です。

設計は [jp-csv-encoding.md](../../../docs/libraries/jp-csv-encoding.md) を参照してください。

## 導入

このフォルダの `jp_csv_encoding` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_csv_encoding import detect_encoding, read_csv_text, read_csv_rows
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_csv_encoding import detect_encoding, read_csv_text, read_csv_rows

detect_encoding(b"\xef\xbb\xbf" + "名前".encode("utf-8"))  # "utf-8-sig"
detect_encoding("名前".encode("utf-8"))                    # "utf-8"
detect_encoding("名前".encode("cp932"))                    # "cp932"

text = read_csv_text("data.csv")    # ファイル全体を文字列で返す
rows = read_csv_rows("data.csv")    # [["名前", "値"], ["ソフト", "1"], ...] の形で返す
```

日本語の別名は次のとおりです。

| 英語名 | 日本語の別名 |
| --- | --- |
| `detect_encoding` | `文字コードを判定` |
| `read_csv_text` | `CSVを読む` |
| `read_csv_rows` | `CSVの行を読む` |

```python
import 日本語

日本語.文字コードを判定("名前".encode("cp932"))  # "cp932"
日本語.CSVを読む("data.csv")                    # 文字列
日本語.CSVの行を読む("data.csv")                # 行のリスト
```

## 判定の規則

判定は、バイト列の先頭から最大 1 MiB（1048576 バイト）までを対象にします。次の順に調べ、最初に当てはまったものを返します。

1. 先頭が UTF-8 の BOM（`EF BB BF`）なら `"utf-8-sig"` を返します。
2. BOM が無く、UTF-8 として復号できれば `"utf-8"` を返します。
3. どちらでもなく、CP932 として復号できれば `"cp932"` を返します。
4. どれでも読めなければ `ValueError` を送出します。

空のバイト列は `"utf-8"` になります。

## 読み込みの規則

- `read_csv_text(path)` と `read_csv_rows(path)` は、ファイルの先頭 1 MiB を読んで文字コードを判定し、そのエンコーディングでファイル全体を読みます。
- ファイルは `newline=""` で開くため、改行は変換されません。`read_csv_rows` の行の分け方は `csv.reader` の既定に従います（引用符の中の改行は 1 つのフィールドになります）。
- UTF-8 の BOM 付きのファイルを読むと、BOM は文字列に含まれません。
- `path` は `str` または `os.PathLike`（例: `pathlib.Path`）を受け付けます。それ以外は `TypeError` です。
- ファイルが無い場合は、標準の `FileNotFoundError` をそのまま送出します。

## エラー

| 例外 | 条件 |
| --- | --- |
| `TypeError` | `detect_encoding` に `bytes` 以外を渡した。`read_csv_text`・`read_csv_rows` に `str` でも `os.PathLike` でもないパスを渡した |
| `FileNotFoundError` | ファイルが存在しない |
| `ValueError` | UTF-8 にも CP932 にも復号できない。判定はできたが、ファイルの途中に、判定した文字コードでは読めないバイトがあった（`UnicodeDecodeError` は `ValueError` の一種） |

## 制限

- 判定はヒューリスティック（推定）です。必ず正しい文字コードを当てるものではありません。
- 判定は先頭 1 MiB だけで行います。先頭の 1 MiB が ASCII や同じ文字コードの範囲に見えても、それより後ろに別の文字コードのバイトがあれば、読み込み時に `ValueError`（`UnicodeDecodeError`）になります。
- 1 MiB 以上のデータでは、先頭 1 MiB の末尾で切れた UTF-8 の文字は許容します。
- BOM 付きの場合は、本文が UTF-8 として正しいかは確かめません。
- CP932 は Python の `cp932` コーデックで扱います。Shift_JIS（JIS X 0208 のみ）や EUC-JP などは判定対象ではありません。
- ファイルは判定用と本読み込み用の 2 回開きます。読む間にファイルが変わると、結果が一致しない場合があります。

## テスト

このフォルダで次を実行します。テストは一時フォルダを使い、リポジトリ内にファイルを残しません。

```bash
cd /home/user/Open-librarys-for-Japanese
python3 -m unittest discover -s Python/original/jp_csv_encoding -p "test_*.py"
```
