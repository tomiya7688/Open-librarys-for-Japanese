# jp_cohen_kappa（Python）

二人の評定者の一致度を、コーエンの κ（カッパ）で求める Python のライブラリです。標準ライブラリだけで動作し、他のライブラリには依存しません。

## 使い方

```python
from jp_cohen_kappa import cohen_kappa

a = [1, 1, 0, 0]
b = [1, 0, 0, 0]
cohen_kappa(a, b)  # 0.5
```

日本語の別名も使えます。

```python
from 日本語 import コーエンのカッパ

コーエンのカッパ([1, 1, 0, 0], [1, 0, 0, 0])  # 0.5
```

## 関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `cohen_kappa(a, b)` | `コーエンのカッパ` | 二つのラベル列の κ を返す |

## 計算式

κ = (p_o − p_e) / (1 − p_e)

- p_o: 完全に一致した割合
- p_e: 偶然の一致の割合（各ラベルについて、二人それぞれの周辺割合の積の和）

## 例外

- 二つの列の長さが違う、または空の場合は `ValueError` です。
- 偶然の一致の割合が 1 の場合（分母 0）は `ValueError` です。
- 戻り値は `float` です。完全一致の場合は 1.0 になります。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_cohen_kappa -p "test_*.py" -v
```
