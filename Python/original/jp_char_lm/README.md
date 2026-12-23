# jp_char_lm

分かち書きのない日本語の文章に対して、文字単位の補間 Kneser-Ney 平滑化による n-gram 言語モデルで文の困惑度（perplexity）を計算するライブラリです。形態素解析や辞書は使わず、標準ライブラリ（`math`・`collections`）だけで動きます。

設計の正本は `docs/libraries/jp-char-lm.md` です。

## 使い方

```python
from jp_char_lm import CharLM

model = CharLM(order=3, discount=0.75)
model.fit(["東京都庁", "大阪府庁"])   # 文の列から n-gram の数を数える
model.perplexity("東京都庁")          # 文の困惑度（float。小さいほど学習データに近い）
```

日本語の名前でも使えます。

```python
import 日本語

モデル = 日本語.文字言語モデル(order=3)
```

## 公開するクラスと関数

| 名前 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `CharLM(order=3, discount=0.75)` | `文字言語モデル` | 学習と評価を行うモデル |
| `CharLM.fit(sentences)` | - | 文の列から n-gram の数を数える（戻り値は None） |
| `CharLM.perplexity(sentence)` | - | 文の困惑度を返す（文字単位、文頭・文末の記号を含む） |

## 計算の方針

- 文頭は `<s>`、文末は `</s>` の記号で表します。文頭は `order - 1` 個付けます。
- 最上位の次数は出現回数を使います。下位の次数は、左に続く異なる文字の数（継続数）を使います。
- 各次数の確率は、割引後の出現割合と下位の確率を足し合わせた補間で求めます。
- 学習していない文字は、語彙サイズの一様分布と補間して扱います。語彙は学習データに現れた文字と文末記号です。
- 式は Kneser と Ney（1995）、Chen と Goodman（1998）の補間 Kneser-Ney 平滑化の説明から自前で書いています。

## 引数の規則

- `order` は int で 1 以上です。`discount` は 0.0 以上 1.0 以下の数です。
- 範囲外（NaN と無限大を含む）や、1 未満の `order` は `ValueError` になります。
- `bool` は数値として扱わず、`TypeError` になります。
- `fit` は 1 文だけの `str` や、要素に `str` 以外がある列を `TypeError` にします。文が 1 つも無いと `ValueError` になります。
- `fit` を呼ぶたびに、前の学習結果は置き換えられます。
- 学習前の `perplexity` は `ValueError` になります。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_char_lm -p "test_*.py" -v
```
