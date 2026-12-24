# jp_ppmi（Python）

## 要約

単語の共起の数から、正の相互情報量（PPMI）と相互情報量（PMI）を計算する Python のライブラリです。標準ライブラリのみを使います。

## 使い方

```python
from jp_ppmi import ppmi, pmi

pairs = [("a", "x"), ("a", "y"), ("b", "x"), ("b", "x")]
ppmi(pairs)  # {("a", "x"): 0.0, ("a", "y"): 0.693..., ("b", "x"): 0.287...}
pmi(pairs)   # 負の値を含む同じ形式の dict
```

日本語の別名は `日本語` モジュールから読み込みます。

```python
from 日本語 import 正の相互情報量, 相互情報量

正の相互情報量(pairs)  # ppmi と同じ
相互情報量(pairs)      # pmi と同じ
```

## 入力と出力

- 入力 `pairs` は `(語, 文脈語)` の tuple の反復可能なものです。
- 空の入力は `ValueError` になります。
- 戻り値は `dict[(語, 文脈語), float]` です。出現が 0 の組は含みません。
- 対数は自然対数です。
- `ppmi` は相互情報量が負の値を 0 にした結果を返します。

## 計算式

- `p(w,c) = count(w,c) / N`
- `p(w) = count(w) / N`（対の第1要素が `w` の数）
- `p(c) = count(c) / N`（対の第2要素が `c` の数）
- `pmi = log(p(w,c) / (p(w) p(c)))`
- `ppmi = max(0, pmi)`

## ファイル

- `jp_ppmi.py`: `ppmi` と `pmi` の実装です。
- `日本語.py`: 日本語の別名（正の相互情報量・相互情報量）です。
- `__init__.py`: 英語名を再公開します。
- `test_jp_ppmi.py`: unittest のテストです。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_ppmi -p "test_*.py" -v
```

## 出典

- Church & Hanks（1990）の相互情報量に基づきます。
- 設計は [jp_ppmi の設計書](../../../docs/libraries/jp-ppmi.md) を参照してください。
