# jp_naive_bayes（Python）

## 要約

文字 n-gram の多項ナイーブベイズで、ラベル付きの文章を分類するライブラリです。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

公開された研究手法を、外部の辞書や形態素解析に頼らずに、日本語の文字列に使うための実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `NaiveBayes(n=2, alpha=1.0)` | class | 学習と分類を行うモデル |
| `NaiveBayes.fit(texts, labels)` | None | 文章とラベルから、ラベルごとの n-gram の数を数える |
| `NaiveBayes.predict(text)` | str | 最も確率の高いラベル（同点はラベルの辞書順で先） |

## 出典と方針

- 出典: McCallum & Nigam, "A Comparison of Event Models for Naive Bayes Text Classification" (1998) の多項モデルと Laplace 平滑化
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- texts と labels の長さが違う、または空の学習は ValueError とします。
- alpha が 0 以下、n が 1 未満は ValueError です。
- 学習していないモデルの predict は ValueError です。
- 対数確率で計算し、0 除算を避けます。

## テスト方針

- 2 つのラベルを明確に分けたデータで正しく分類されること。
- 語彙にない文字の扱い（平滑化）。
- 不正な引数の例外。

## 実装での判断

- （実装後に記入します）
