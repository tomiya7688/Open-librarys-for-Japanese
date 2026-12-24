# jp_kneser_ney

分かち書きのない日本語の文字列に対して、文字の n-gram 言語モデルの確率を推定するライブラリです。Kneser-Ney 平滑化（interpolated 版）を使うため、学習に無い文字の並びにも 0 でない確率を与えます。標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-kneser-ney.md` です。

## 使い方

```python
from jp_kneser_ney import KneserNeyModel, perplexity

model = KneserNeyModel(order=2, discount=0.75).fit("東京都庁の東京タワー")
model.prob("東京", "タ")   # 文脈のあとに文字が続く確率（float）
perplexity(model, "東京")  # テキストに対する平均の複雑さ（float）
```

日本語の名前でも使えます。

```python
import 日本語

model = 日本語.平滑化モデル(order=2).fit("東京都庁の東京タワー")
日本語.複雑さ(model, "東京")
```

## 公開する関数とクラス

| 名前 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `KneserNeyModel(order=2, discount=0.75)` | `平滑化モデル` | `fit(text)` で学習し、`prob(context, char)` で確率を返す |
| `perplexity(model, text)` | `複雑さ` | テキストに対する平均の複雑さを `float` で返す |

- `fit` は学習結果を作り直し、自分自身を返します。
- `prob` は学習の前に呼ぶと `RuntimeError` になります。

## 計算の方針

- 単位は 1 文字です。文頭は開始記号で埋めます。
- 式は Kneser と Ney（1995）の interpolated Kneser-Ney 平滑化です。割引の値は `discount` で指定します。
- 最低次数（一元）の継続確率は、直前に現れる異なり文字数で与えます。
- 未知の文字は、既知の文字と同じ仕組みで、一様な値（1 / (異なり文字数 + 1)）を基にした確率になります。どの文脈でも、既知の文字と未知の文字 1 種類の確率の合計は 1 になります。

## 引数の規則

- `order` は 1 以上の `int` です。`discount` は 0 より大きく 1 未満の数です。
- `bool` は数値として扱わず、`TypeError` になります。範囲外（NaN と無限大を含む）は `ValueError` になります。
- `fit` の `text` は `str` で、1 文字以上が必要です。
- `prob` の `char` は長さ 1 の `str` です。`context` は `str` で、次数より長ければ末尾だけを使います。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_kneser_ney -p "test_*.py" -v
```
