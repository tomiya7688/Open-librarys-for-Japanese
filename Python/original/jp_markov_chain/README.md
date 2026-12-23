# jp_markov_chain（Python）

文字 n-gram のマルコフ連鎖を学習し、固定の乱数種で日本語の文字列を生成するライブラリです。外部の辞書や形態素解析は使いません。

## 使い方

```python
from jp_markov_chain import MarkovChain

model = MarkovChain(order=2, seed=0)
model.fit("今日は良い天気ですね。明日も良い天気になるでしょう。")
print(model.generate(20))            # 学習データの先頭 2 文字から生成
print(model.generate(20, start="良い"))  # 開始文字列を指定して生成
```

日本語の別名を使う場合は、`日本語.py` を読み込みます。

```python
from 日本語 import マルコフ連鎖

model = マルコフ連鎖(order=2, seed=0)
```

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `MarkovChain(order=2, seed=0)` | クラス | 学習と生成を行うモデル |
| `MarkovChain.fit(text)` | None | 文字列から n-gram の遷移の数を数える（呼ぶたびに置き換える） |
| `MarkovChain.generate(length, start=None)` | str | 指定の文字数以内の文字列を生成する |

日本語の別名は `日本語.py` にあり、`マルコフ連鎖` と `文字マルコフ連鎖` が `MarkovChain` と同じクラスを指します。

## 注意点

- `order` は 1 以上の整数です。1 未満は `ValueError`、整数以外は `TypeError` になります。
- `generate` の前に `fit` で学習してください。学習前は `ValueError` になります。
- `length` は 0 以上の整数です。結果は `length` 文字以内で、`start` で始まります。`start` が `length` より長いときは切り詰めます。
- `start` は `order` 文字以上の文字列にしてください。短いと `ValueError` になります。
- 遷移先がない文脈に当たると、生成はそこで止まり、それまでの文字列を返します。例外にはなりません。
- 同じ `seed` と同じ学習データなら、同じ文字列になります。乱数は生成の呼び出しごとに `seed` から作り直すため、呼び出し順には影響されません。
- 生成される文字は、学習データに含まれる文字だけです。`start` に学習データにない文字を渡すと、その文字はそのまま出力に残ります。
- 学習データが短く、`order` 文字以下のときは遷移が作られません。
- 生成文は統計的な並びにすぎず、意味や正しさは保証しません。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_markov_chain -p "test_*.py" -v
```
