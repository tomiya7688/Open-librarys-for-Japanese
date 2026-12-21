# jp_mojibake（Python）

UTF-8 の日本語が Shift_JIS（cp932）として読まれたときの文字化けを検出し、可能なら元に戻す小さなライブラリです。標準ライブラリだけで動きます。

> **注意**: 判定は経験的な規則です。確実な判定ではありません。正しい日本語でも疑わしい文字が多ければ True になり、文字化けしていても False になることがあります。大事なデータを扱う前に、必ず人の目で確かめてください。

## 関数

| 英語名 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `mojibake_score(text)` | `文字化け度` | 疑わしい文字の割合を 0.0 以上 1.0 以下で返す |
| `looks_mojibake(text, threshold=0.2)` | `文字化け判定` | 文字化け度が閾値以上かを bool で返す |
| `repair_mojibake(text)` | `文字化け修復` | cp932 として読まれた文字列を UTF-8 として読み直す。できなければ元の文字列を返す |

## 使い方

```python
from jp_mojibake import mojibake_score, looks_mojibake, repair_mojibake

garbled = "こんにちは".encode("utf-8").decode("cp932")  # 誤読の例
looks_mojibake(garbled)          # True
repair_mojibake(garbled)         # "こんにちは"
looks_mojibake("こんにちは")      # False
```

日本語の名前でも使えます。

```python
import 日本語

日本語.文字化け判定("こんにちは")  # False
```

`日本語.py` は、このディレクトリをパスに入れて使います（`jp_mojibake` と同じ階層）。

## 判定の規則

- 疑わしい文字は、UTF-8 の日本語を cp932 で読んだときによく出る漢字（縺・繧・繝・蜷・窶・蜈）と、Latin-1 の誤読（Ã・â・€）の 9 文字だけです。
- 文字化け度は、疑わしい文字の数を空白を除いた文字数で割った値です。空文字や空白だけの文字列は 0.0 です。
- `looks_mojibake` は、文字化け度が閾値以上なら True を返します。閾値は 0.0 以上 1.0 以下で、範囲外は `ValueError` です。
- `repair_mojibake` は、`text.encode("cp932").decode("utf-8")` を試します。符号化や復号に失敗したら、元の文字列をそのまま返します。

## エラー

- 引数が str でないとき（bytes や None を含む）は `TypeError` です。
- 閾値が数値でないとき（bool を含む）は `TypeError`、範囲外や NaN のときは `ValueError` です。

## ファイル

- `jp_mojibake.py`: 本体
- `日本語.py`: 日本語の別名
- `__init__.py`: 英語名の再公開
- `test_jp_mojibake.py`: 単体テスト

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_mojibake -p "test_*.py" -v
```

設計の正本は `docs/libraries/jp-mojibake.md` です。
