# jp_readability（Python）

日本語の文章から、読みやすさの特徴量を透明な数値として取り出す Python のライブラリです。標準ライブラリだけで動きます。

## 注意: 総合点は出しません

このライブラリは「読みやすさの総合点」を返しません。各特徴量を定義どおりに数えるだけで、重み付けや式は含みません。総合点の式は出典を確認してから、別の関数として追加する予定です。

## 使い方

```python
from jp_readability import text_features

text_features("今日は晴れです。明日は雨です。")
# {
#   "sentence_count": 2,
#   "mean_sentence_length": 6.5,
#   "kanji_ratio": 0.4,        # 漢字 6 / 全文字 15
#   "hiragana_ratio": 0.4666...,  # ひらがな 7 / 全文字 15
#   "katakana_ratio": 0.0,
#   "comma_per_sentence": 0.0,
# }
```

日本語の別名 `文章特徴` も使えます。

```python
from 日本語 import 文章特徴

文章特徴("ああ。いい。")["sentence_count"]  # 2
```

## 返す項目

| キー | 意味 |
| --- | --- |
| `sentence_count` | 文の数 |
| `mean_sentence_length` | 文の文字数の平均。空白を除き、区切り記号（。！？）は含めない |
| `kanji_ratio` | 漢字の割合 |
| `hiragana_ratio` | ひらがなの割合 |
| `katakana_ratio` | カタカナの割合 |
| `comma_per_sentence` | 文あたりの読点（、）の数 |

## 規則

- 文の分割は 。！？ と改行で行います。空白だけの断片は文として数えません。
- 割合は、空白を除いた全文字数で割ります。区切り記号や読点も分母に含みます。
- 漢字は U+3400〜U+4DBF、U+4E00〜U+9FFF、U+F900〜U+FAFF です。々（U+3005）は含めません。
- ひらがなは U+3040〜U+309F、カタカナは U+30A0〜U+30FF のブロック全体です。長音記号「ー」はカタカナに数えます。
- 文が1つも無い場合（区切り記号だけの文字列など）は、平均と文あたりの読点数を 0.0 にします。

## エラー

- 空文字や空白だけの文字列は `ValueError` です。
- str 以外の値は `TypeError` です。

## テスト

```bash
python3 -I -m unittest discover -s Python/original/jp_readability -p "test_*.py" -v
```

## 関連

- 設計書: `docs/libraries/jp-readability.md`
