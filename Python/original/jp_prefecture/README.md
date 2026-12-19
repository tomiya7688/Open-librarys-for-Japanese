# jp_prefecture（Python）

都道府県の JIS コード（01〜47）・都道府県名・短い名前・ふりがな・地方区分を扱う Python のライブラリです。都道府県名から JIS コードを引き、コードから名前を引けます。標準ライブラリだけを使い、外部依存はありません。対応する Python は 3.8 以上です。

設計は [jp-prefecture.md](../../../docs/libraries/jp-prefecture.md) を参照してください。

## 導入

このフォルダの `jp_prefecture` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_prefecture import from_code, from_name, all_prefectures, region_of
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_prefecture import from_code, from_name, all_prefectures, region_of

p = from_code(13)          # Prefecture(code=13, name="東京都", short_name="東京", kana="とうきょうと", region="関東")
from_code("01").name       # "北海道"
from_name("東京").code     # 13（「東京都」「とうきょう」「トウキョウ」も同じ）
from_name("京都府").code   # 26（「京都」「きょうと」も同じ）
len(all_prefectures())     # 47（コード順のリスト）
region_of(p)               # "関東"
```

日本語の別名は次のとおりです。

```python
import 日本語

日本語.コードから(13)      # from_code と同じ
日本語.名前から("東京")     # from_name と同じ
日本語.全都道府県()         # all_prefectures と同じ
日本語.地方区分(p)          # region_of と同じ
```

## 公開する関数

| 関数 | 引数 | 戻り値 | 役割 |
| --- | --- | --- | --- |
| `from_code(code)` | 整数 1〜47、または 2 桁の数字文字列（`"01"` など） | `Prefecture` | JIS コードから都道府県を返す |
| `from_name(name)` | 都道府県名の文字列 | `Prefecture` | 名前（表記の揺れを含む）から都道府県を返す |
| `all_prefectures()` | なし | `list[Prefecture]`（47 件、コード順） | 全都道府県を返す（毎回新しいリスト） |
| `region_of(prefecture)` | `Prefecture` | `str` | 地方区分を返す |

`Prefecture` は変更できない（frozen の）dataclass で、次のフィールドを持ちます。

| フィールド | 意味 | 例（13） |
| --- | --- | --- |
| `code` | JIS コード（整数） | `13` |
| `name` | 都道府県名 | `"東京都"` |
| `short_name` | 短い名前 | `"東京"` |
| `kana` | ふりがな（平仮名） | `"とうきょうと"` |
| `region` | 地方区分 | `"関東"` |

## 規則

- コードは JIS X 0401 の 01（北海道）〜 47（沖縄県）です。
- `from_code` は、整数 1〜47 と 2 桁の数字文字列を受け付けます。文字列は全角数字も受け付けます（NFKC で半角にします）。前後の空白は受け付けません。
- `from_name` は「都」「府」「県」の有無を区別しません（「京都」「京都府」は同じ）。北海道は「北海道」「ほっかいどう」だけを受け付けます（「北海」は不可）。
- `from_name` は、全角英数字を NFKC で正規化し、前後の空白（半角・全角）を取り除いてから比べます。ふりがなは平仮名に直して比べるので、カタカナ入力も受け付けます。
- 見つからない場合（空文字や空白だけを含む）は `ValueError` を出します。
- 型が違う場合は `TypeError` を出します。`bool`（`True`・`False`）は整数として受け付けず `TypeError` になります。
- `from_code` の範囲外（0・48・`"00"`・`"48"`・`"1"` など）は `ValueError` になります。
- `region_of` に `Prefecture` 以外を渡すと `TypeError` になります。

## 地方区分

北海道・東北・関東・中部・近畿・中国・四国・九州・沖縄 の 9 区分です。北海道と沖縄は、それぞれ 1 県だけの区分です。

| 地方区分 | 都道府県 |
| --- | --- |
| 北海道 | 北海道 |
| 東北 | 青森・岩手・宮城・秋田・山形・福島 |
| 関東 | 茨城・栃木・群馬・埼玉・千葉・東京・神奈川 |
| 中部 | 新潟・富山・石川・福井・山梨・長野・岐阜・静岡・愛知 |
| 近畿 | 三重・滋賀・京都・大阪・兵庫・奈良・和歌山 |
| 中国 | 鳥取・島根・岡山・広島・山口 |
| 四国 | 徳島・香川・愛媛・高知 |
| 九州 | 福岡・佐賀・長崎・熊本・大分・宮崎・鹿児島 |
| 沖縄 | 沖縄 |

## テスト

このフォルダで次のコマンドを実行します（リポジトリのルートから）。

```
python3 -m unittest discover -s Python/original/jp_prefecture -p "test_*.py"
```
