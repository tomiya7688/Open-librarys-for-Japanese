# jp_tdigest（C++17）

## 要約

数値の列を少ない記憶量で要約し、分位点を近似して求める t-digest のヘッダライブラリです。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

大量のレイテンシーや文字数などの分布を、全データを持たずに中央値や 99 パーセンタイルで表せます。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `tdigest(compression=100)` | class | 値を追加して要約するクラス |
| `tdigest::add(value)` | void | 値を 1 つ追加する（NaN は std::invalid_argument） |
| `tdigest::quantile(q)` | double | 分位点 q（0.0〜1.0）の近似値。データが無ければ std::logic_error |

## 出典と方針

- 出典: Dunning & Ertl, "Computing Extremely Accurate Quantiles Using t-Digests" (2019)
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- compression は 1 以上です。0 以下は std::invalid_argument です。
- q が 0.0〜1.0 の外なら std::invalid_argument です。
- 要約の重心は、compression に応じた数に抑えます。
- 所有権は標準コンテナだけを使います。

## テスト方針

- 一様乱数の分位点が真の値に近いこと（許容誤差つき、固定 seed）。
- 単一の値、同じ値の繰り返し。
- ASan・UBSan と clang-tidy の検査を通すこと。

## 実装での判断

- （実装後に記入します）
