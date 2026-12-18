# kanji_numeral

算用数字（アラビア数字）と漢数字、大字を相互に変換する Python のライブラリです。

設計は [kanji-numeral の設計書](../../../docs/libraries/kanji-numeral.md) にあります。

## 導入

- 外部依存はありません。標準ライブラリだけを使います。
- Python 3.8 以上で動きます。
- このフォルダ（`kanji_numeral`）を置いて、インポートして使います。

## 使い方

```python
from kanji_numeral import to_kanji, to_arabic, to_daiji

to_kanji(1234)        # "千二百三十四"
to_kanji(10000)       # "一万"
to_kanji(0)           # "零"
to_kanji(-5)          # "負五"

to_arabic("千二百三十四")  # 1234
to_arabic("二百〇五")      # 205
to_arabic("二百零五")      # 205
to_arabic("零")            # 0

to_daiji(1234)        # "壱阡弐佰参拾肆"
```

日本語の別名も使えます。

```python
from kanji_numeral.日本語 import 漢数字に変換, 算用数字に変換, 大字に変換

漢数字に変換(1234)          # "千二百三十四"
算用数字に変換("千二百三十四")  # 1234
大字に変換(1234)            # "壱阡弐佰参拾肆"
```

## 関数

| 関数 | 別名 | 役割 |
| --- | --- | --- |
| `to_kanji(number)` | `漢数字に変換` | 整数を漢数字にする |
| `to_arabic(text)` | `算用数字に変換` | 漢数字の文字列を整数にする |
| `to_daiji(number)` | `大字に変換` | 整数を大字（壱・弐・参など）にする |

## 注意点

- 対象は整数だけです。小数は扱えません。
- 範囲は絶対値で 9999兆9999億9999万9999 までです。範囲の外は `ValueError` になります。
- 負の数は「負」を付けて変換します。
- 漢数字では「一十」は「十」、「一百」は「百」のように、位の一を省略します。一万などの単位の前の一は省略しません。
- `to_arabic` は「零」と「〇」の両方を 0 として受け付けます。「二百〇五」と「二百零五」は、どちらも 205 になります。
- `to_arabic` は漢数字だけを受け付けます。大字（壱・萬など）や前後の空白は `ValueError` になります。
- 整数ではない値（小数や文字列など）を `to_kanji`・`to_daiji` に渡すと `TypeError` になります。

## テスト

```
cd Python/original/kanji_numeral
python3 -m unittest test_kanji_numeral -v
```
