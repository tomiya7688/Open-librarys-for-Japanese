# jp_kneser_ney（Python）

## 要約

Kneser-Ney 平滑化で、文字の n-gram 言語モデルの確率を推定する Python のライブラリです。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

未出現の組み合わせに、低めでも妥当な確率を与えるための平滑化を行う処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `KneserNeyModel(order=2, discount=0.75)` | `平滑化モデル` | fit(text) と prob(context, char) を持つ（interpolated 版） |
| `perplexity(model, text)` | `複雑さ` | テキストに対する平均の複雑さを float で返す |

## 出典と方針

- Kneser と Ney（1995）の interpolated Kneser-Ney 平滑化。割引の値は discount で指定する。式は自前で書く。

## 規則

- order は 1 以上の int。discount は 0 より大きく 1 未満（範囲外は ValueError）。
- 文頭は開始記号で埋める。学習前の prob は RuntimeError。
- bool は数値として受け付けない（TypeError）。文字列以外の text は TypeError。
- 最低次数（一元）の継続確率は、直前に現れる異なり文字数で与える。

## テスト方針

- 小さな例で確率の総和が 1 になることを確認する（文脈ごと）。
- 学習に無い文字の確率が 0 にならないことを確認する。
- 不正な order と discount を検査する。

## 実装での判断

- （実装後に記入します）
