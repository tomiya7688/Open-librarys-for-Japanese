# jp_knn（Python）

## 要約

k 近傍法（k-NN）で、点を最も近い既知の点のラベルの多数決により分類する Python のライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 26件）
- 最終確認日: 2026-12-23

## 目的

少ない学習データで、距離に基づく簡単な分類を行うための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `KNNClassifier(k=3)` | `k 近傍分類器` | fit(points, labels) と predict(points) を持つ |
| `predict_one(model, point)` | `1 点の予測` | 1 点のラベルを返す |

## 出典と方針

- Cover と Hart（1967）の k-NN。距離計算は自前で書く。

## 規則

- fit は points と labels の長さが一致する必要がある。違反は ValueError。
- k は 1 以上で、学習点数以下。超えると ValueError。
- 得票が同数の場合は、同数のラベルのうち最も近い点のラベルを採用する（それでも同じなら学習データの先頭に近い方）。
- fit 前の predict は RuntimeError。距離はユークリッド距離。

## テスト方針

- 直線で分かれる 2 群の分類を確認する。
- 同数の得票の扱いを確認する。
- 未学習の predict と長さの不一致を検査する。

## 実装での判断

- 同数得票の場合、同数のラベルのうち各ラベルの最も近い近傍を比べ、近い方を採る。近傍は (距離, 番号) の順で先頭 k 点（同距離は学習データの番号が小さい方）。
- 「1 点の予測」は先頭が数字で識別子にできないため、日本語.py で globals() に登録する。
- k は int 以外（bool を含む）が TypeError。k < 1 は ValueError（コンストラクタで検査）。k が学習点数を超えると fit で ValueError。
- fit は検査が全て通ってから状態を置き換える（失敗時は前の学習データを保持）。fit は self を返す。
- points と labels は list か tuple のみ（TypeError）。labels はハッシュ可能が必要。
- 点は次元 1 以上。学習データどうし、予測点との次元が一致しないと ValueError。
- 成分は int と float（bool を除く）かつ有限。NaN・無限大は ValueError、非数値は TypeError。
- predict の空 list は [] を返す（未学習なら空でも RuntimeError）。
