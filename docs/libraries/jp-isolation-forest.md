# jp_isolation_forest（Python）

## 要約

孤立化森（Isolation Forest）で、数値の点群から外れ値のスコアを計算する Python のライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 28件）
- 最終確認日: 2026-12-23

## 目的

分布を仮定せず、少ない分割で孤立する点を外れ値とみなすための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `IsolationForest(n_trees=100, sample_size=256, seed=0)` | `孤立化森` | fit(points) と score(points) を持つ |
| `anomaly_scores(points, n_trees=100, sample_size=256, seed=0)` | `異常スコア` | 各点のスコア（0 から 1 付近、大きいほど外れ値）を list で返す |

## 出典と方針

- Liu, Ting, Zhou（2008）の Isolation Forest。平均経路長の正規化は c(n) を使う。式は自前で書く。

## 規則

- points は同じ次元の数値の list か tuple。次元の不一致、NaN・無限大は ValueError。
- sample_size は 2 以上。点数より大きい場合は点数に切り詰める。n_trees は 1 以上。
- 乱数は seed で固定し、同じ seed では同じ結果になるようにする（標準の random モジュールを使う）。
- bool は数値として受け付けない（TypeError）。

## テスト方針

- 外れた点のスコアが高くなることを、固定された例で確認する。
- 同じ seed で結果が同じになることを確認する。
- 不正な sample_size と次元の不一致を検査する。

## 実装での判断

- 高さの上限は ceil(log2(部分標本数))。部分標本数が 1 なら 0。部分標本は random.Random(seed).sample で重複なしに選ぶ。
- 分割する次元は、最小 < 最大の次元の中から一様に選ぶ。全次元で同じ値なら葉にする。分割値は (最小, 最大] の一様乱数で、左右が空にならないよう下限ちょうどなら最大に寄せる。
- c(n) の H(n-1) は正確な調和数（lru_cache 付き）を使う。c(2) = 1 になるため。点が 1 つだけのときは全点のスコアを 0.5 にする。
- score の前に fit が無ければ RuntimeError。空の点群は fit で ValueError、score・anomaly_scores では空の list。次元 0 の点は ValueError。
- sample_size・n_trees・seed は int（bool 除く）のみ。fit は自分自身を返す。
