# jp_tfidf（Python）

## 要約

文字 n-gram の TF-IDF ベクトルと、コサイン類似度を計算するライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 17件）
- 最終確認日: 2026-12-23

## 目的

日本語の文章を、外部の辞書や形態素解析に頼らずに扱うための、研究手法の実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `tfidf_vectors(documents, n=2)` | list[dict[str, float]] | 文書ごとの n-gram の重み辞書 |
| `cosine_similarity(u, v)` | float | 2 つのベクトルのコサイン類似度（0.0〜1.0） |

## 出典と方針

- 出典: Salton & Buckley, "Term-weighting approaches in automatic text retrieval" (1988) の TF-IDF（対数の tf と idf = log(N/df) + 1）
- 方針: 出典の手法の説明だけから、式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- tf は 1 + log(出現回数)、idf は log(N / df) + 1 とします。
- 空のベクトルとの類似度は 0.0 とします。
- documents が空の列のときは空の列を返します。
- n が 1 未満なら ValueError とします。

## テスト方針

- 同じ文書同士の類似度が 1.0 になること（空でない場合）。
- 共通の n-gram がない文書の類似度が 0.0 になること。
- 空ベクトルの扱い。

## 実装での判断

- 重みは正規化せず tf × idf の積のまま返します。長さの違いはコサイン類似度で吸収し、類似度は 0.0〜1.0 に丸めます（浮動小数点の誤差対策）。
- 型の検査（documents が list で要素が str、n が int で bool 不可、cosine の引数が dict で値が数値）は、既存の jp_bm25 にならって TypeError にしました。n < 1 は ValueError です。
- 2 文字未満の文書は空の dict とし、空ベクトルとの類似度は 0.0 です。
