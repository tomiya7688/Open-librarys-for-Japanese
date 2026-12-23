# jp_minhash（Python）

## 要約

文字 2-gram の集合から MinHash の署名を作り、Jaccard 類似度を推定するライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 22件）
- 最終確認日: 2026-12-23

## 目的

日本語の文章を、外部の辞書や形態素解析に頼らずに扱うための、研究手法の実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `minhash_signature(text, num_perm=128, seed=0)` | list[int] | 並べ替え（ハッシュ関数）ごとの最小値の列 |
| `estimate_jaccard(sig_a, sig_b)` | float | 署名の一致する割合（0.0〜1.0） |
| `bigram_set(text)` | frozenset[str] | 文字 2-gram の集合（空白は除かない） |

## 出典と方針

- 出典: Broder, "On the resemblance and containment of documents" (1997) の MinHash
- 方針: 出典の手法の説明だけから、式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- ハッシュは `hashlib.blake2b` を seed 付きで使い、結果を再現可能にします。
- 署名の長さが異なる、または空の署名は ValueError とします。
- 2-gram が 0 個の文字列の署名は、全要素を最大値とします。
- 日本語の別名は `署名`・`ジャッカード推定` とします。

## テスト方針

- 同一文字列の推定値が 1.0 になること。
- 完全に異なる文字列の推定値が小さいこと。
- 同じ seed で同じ署名になること。

## 実装での判断

- ハッシュは `blake2b`（digest 8 バイト）。seed を key、並べ替えの番号を salt に使います。文字列は UTF-8（surrogatepass）で符号化します。
- seed は 0 以上 2^64 未満の int だけ受け付けます（範囲外は ValueError）。num_perm は 1 以上の int だけ（1 未満は ValueError）。型違いは TypeError で、bool は拒否します。
- 別名は「署名」「ジャッカード推定」の 2 つだけです。bigram_set には別名を付けていません。
