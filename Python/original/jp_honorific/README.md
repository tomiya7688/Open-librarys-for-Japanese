# jp_honorific（Python）

氏名に敬称（様・さん・先生・殿・君）を付け、姓名の順を入れ替える小さなライブラリです。
標準ライブラリだけで動きます（`re` を使います）。

設計の正本は `docs/libraries/jp-honorific.md` です。

## 使い方

```python
from jp_honorific import add_honorific, reverse_name_order

add_honorific("山田")            # "山田様"（既定は「様」）
add_honorific("山田", "さん")    # "山田さん"
add_honorific("山田様")          # "山田様"（同じ敬称で終わるので重ねない）

reverse_name_order("山田 太郎")       # "太郎 山田"
reverse_name_order("山田\u3000太郎")  # "太郎\u3000山田"（全角の空白も同じ扱い）
```

日本語の別名も使えます（同じ関数です）。

```python
import 日本語

日本語.敬称を付ける("山田", "先生")     # "山田先生"
日本語.姓名を入れ替える("山田 太郎")    # "太郎 山田"
```

## 公開する関数

| 英語名 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `add_honorific(name, honorific="様")` | `敬称を付ける` | 氏名に敬称を付けて返す |
| `reverse_name_order(text)` | `姓名を入れ替える` | 「山田 太郎」を「太郎 山田」にする |

## 敬称の表

| 敬称 | 例 | 結果 |
| --- | --- | --- |
| 様（既定） | `add_honorific("山田")` | 山田様 |
| さん | `add_honorific("山田", "さん")` | 山田さん |
| 先生 | `add_honorific("山田", "先生")` | 山田先生 |
| 殿 | `add_honorific("山田", "殿")` | 山田殿 |
| 君 | `add_honorific("山田", "君")` | 山田君 |

上の 5 つ以外（例: ちゃん）は `ValueError` になります。

## 規則

- 入力は `str` です。それ以外は `TypeError` になります。
- 敬称は様・さん・先生・殿・君だけです。既定は「様」です。
- 空の氏名（空白だけを含む氏名を含む）は `ValueError` になります。
- 氏名が既に同じ敬称で終わるときは、重ねずにそのまま返します。
- `reverse_name_order` は、半角または全角の空白 1 つで区切られた 2 語だけを扱います。
  区切りがない、または 3 語以上は `ValueError` になります。
- 連続した空白や前後の空白も 2 語の形にならないため `ValueError` になります。
- 区切りの空白は、入力の文字（半角か全角）をそのまま使います。

## テスト

```bash
cd Python/original
python3 -I -m unittest discover -s jp_honorific -p "test_*.py"
```
