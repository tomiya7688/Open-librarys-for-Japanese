# jp_average_precision（Python）

順位付きの正解フラグ列から平均適合率（AP）を求めるライブラリです。外部ライブラリには依存しません（標準ライブラリのみ）。

## 使い方

```python
from jp_average_precision import average_precision
from 日本語 import 平均適合率

average_precision([True, False, True])   # 5/6 ≈ 0.8333
平均適合率([True, False, True])            # 同じ関数（日本語の別名）
```

## 仕様

- 引数 `relevant_flags` は順位順の bool の列です。先頭が順位 1 です。
- 順位 k で正解のとき、順位 k までの適合率（正解数 / k）を足し、正解の総数で割ります。
- 正解が 1 つも無いときは `0.0` を返します。
- 空の列は `ValueError`、bool 以外の要素は `TypeError` を送出します。
- 分母は結果列に現れた正解の数です。列の外にある正解は数えません。

## 例

| 入力 | 計算 | 結果 |
| --- | --- | --- |
| `[True, True, True]` | (1/1 + 2/2 + 3/3) / 3 | 1.0 |
| `[False, True]` | (1/2) / 1 | 0.5 |
| `[False, False]` | 正解なし | 0.0 |

## ファイル

- `jp_average_precision.py`: 本体（`average_precision`）
- `日本語.py`: 日本語の別名（`平均適合率`）
- `__init__.py`: 英語名の再公開
- `test_jp_average_precision.py`: 単体テスト

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_average_precision -p "test_*.py" -v
```
