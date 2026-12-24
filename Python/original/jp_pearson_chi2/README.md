# jp_pearson_chi2

分割表の Pearson のカイ二乗検定で、二つのカテゴリ変数の独立性を調べる Python ライブラリです。外部の数値ライブラリは使わず、標準ライブラリだけで動きます。

## 使い方

```python
from jp_pearson_chi2 import chi2_independence

stat, df, p = chi2_independence([[10, 20], [30, 40]])
print(stat, df, p)  # 統計量、自由度、p 値
```

日本語の別名も使えます。

```python
from 日本語 import カイ二乗独立性検定

stat, df, p = カイ二乗独立性検定([[10, 20], [30, 40]])
```

## 入力

- `table` は、同じ長さの非負整数の行の列です（list または tuple）。
- 2 行 2 列以上が必要です。
- 周辺度数（行和・列和）に 0 がある表は検定できません。

## 戻り値

`(統計量, 自由度, p 値)` のタプルです。統計量と p 値は float、自由度は int です。

- 期待度数は E = 行和 × 列和 / 総数 です。
- 統計量は χ² = Σ(O − E)² / E です。
- 自由度は (行数 − 1)(列数 − 1) です。
- p 値は自由度 df のカイ二乗分布の上側確率 Q(df/2, χ²/2) です。

## エラー

- `TypeError`: table・行が list / tuple でない、または要素が bool・整数以外。
- `ValueError`: 行数・列数が 2 未満、行の長さが不揃い、負の要素、周辺度数に 0 がある。

## 注意

- 期待度数が小さい表では、カイ二乗近似の精度が下がります。
- p 値は連分数と級数による数値計算です。テストでは既知の値と 1e-9 程度で一致することを確認しています。

## ファイル

- `jp_pearson_chi2.py`: 本体（`chi2_independence`）。
- `日本語.py`: 日本語の別名（`カイ二乗独立性検定`）。
- `__init__.py`: 英語名の再公開。
- `test_jp_pearson_chi2.py`: 単体テスト。

## テスト

```bash
python3 -I -m unittest discover -s Python/original/jp_pearson_chi2 -p "test_*.py" -v
```
