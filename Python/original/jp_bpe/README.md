# jp_bpe（Python）

文字列の隣接する文字のペアを、頻出のものから順に結合して語彙を作る Byte-Pair Encoding（BPE）の学習・分割・復元を行うライブラリです。外部の辞書や形態素解析は使いません。

設計の正本は [docs/libraries/jp-bpe.md](../../../docs/libraries/jp-bpe.md) です。

## 使い方

```python
from jp_bpe import BPE

model = BPE()
model.fit(["日本語の文章です。", "日本語を処理します。"], merges=10)

tokens = model.encode("日本語の処理")   # list[str]
text = model.decode(tokens)            # str（元の文字列に戻る）
```

日本語の名前で使う場合は、`日本語` モジュールを読み込みます。

```python
import 日本語

model = 日本語.バイトペア符号化()
model.学習(["日本語の文章です。"], merges=5)
tokens = model.符号化("日本語")
model.復号(tokens)  # "日本語"
```

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `BPE.fit(texts, merges=10)` | None | 文章の列から、頻出の隣接ペアを merges 回結合する規則を学習する |
| `BPE.encode(text)` | list[str] | 学習した規則で文字列を分割する |
| `BPE.decode(tokens)` | str | 分割した列を元の文字列に戻す |

日本語の別名は次のとおりです。

| 英語名 | 日本語名 |
|---|---|
| `BPE`（クラス） | `バイトペア符号化` |
| `fit` | `学習` |
| `encode` | `符号化` |
| `decode` | `復号` |

## 注意点

- `merges` は 0 以上の int です。負の値は `ValueError`、int 以外（bool を含む）は `TypeError` になります。`merges=0` のときは規則が空になり、文字単位の分割になります。
- 結合できるペアが無くなると、`merges` に達していなくても学習を終えます。
- 同じ頻度のペアは、ペアの `(左, 右)` の辞書順で先のものを選びます。同じ入力からは同じ規則が得られます。
- 各文章の中だけでペアを数えます。文章をまたぐ文字は結合されません。
- `fit` の `texts` は文字列の反復可能オブジェクトで指定します。単独の `str` は `TypeError` になります。
- `decode` の `tokens` も同様に、単独の `str` は `TypeError` になります。
- 学習していないモデルの `encode` は、文字単位の分割を返します。
- 規則は学習した順に適用します。順序が変わると分割結果も変わります。
- 学習は規則を1つずつ適用する単純な実装です。大量の文章を扱うと時間がかかります。
- `decode(encode(x)) == x` が成り立ちます。空文字列は空のリストになり、空文字列に戻ります。

## 出典と方針

- 出典: Gage (1994) の圧縮手法。サブワード分割への応用は Sennrich, Haddow & Birch (2016) の考え方。
- 出典の手法の説明だけから自前で実装しています。既存の実装のコードは読んでいません。外部ライブラリには依存しません。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_bpe -p "test_*.py" -v
```
