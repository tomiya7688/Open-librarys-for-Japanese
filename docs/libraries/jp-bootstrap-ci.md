# jp_bootstrap_ci（Python）

## 要約

ブートストラップ法（パーセンタイル法）で統計量の信頼区間を求める Python のライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 9件）
- 最終確認日: 2026-12-24

## 目的

標本から繰り返し復元抽出し、統計量の分布から区間を近似するための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bootstrap_ci(values, statistic, n_resamples, confidence, seed)` | `ブートストラップ信頼区間` | (下限, 上限) を返す。乱数は seed で再現可能 |

## 出典と方針

- Efron（1979）のブートストラップ。パーセンタイル区間は一般的な定義どおり。
- 式とアルゴリズムは公開された記述から自前で書く。既存の実装のコードは読まない。

## 規則

- values は 1 以上の数値列。空は ValueError。
- n_resamples は 1 以上の int。confidence は 0 より大きく 1 未満の float。
- seed は int。同じ seed で同じ結果になる（random.Random を使う）。
- statistic は呼び出し可能なものだけ受け付ける。

## テスト方針

- seed を固定して結果が再現すること。
- 平均の区間が標本の範囲に収まること。
- 引数の検査の例外。

## 実装での判断

- パーセンタイルは線形補間（位置 p×(n−1)）。端点 0 と 1 は分布の最小値と最大値。
- 値の検査は ValueError（空・非有限・n_resamples ≤ 0・confidence の範囲外）、型の検査は TypeError（bool を含む）。
- values は list() でコピーしてから使う。復元抽出は random.Random(seed).choices を n_resamples 回行う。
