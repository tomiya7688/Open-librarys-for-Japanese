# jp_dtw（Python）

## 要約

動的時間伸縮（DTW）で、長さの違う二つの数値列の距離を求める Python のライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 32件）
- 最終確認日: 2026-12-23

## 目的

話し方の速さが違う音声の韻律や、筆跡の時系列のように、長さが違う列の類似度を比べるための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `dtw_distance(a, b, window=None)` | `DTW 距離` | 累積距離の最小値を float で返す |
| `dtw_path(a, b, window=None)` | `対応経路` | (距離, 対応の組の list) を返す |

## 出典と方針

- Sakoe と Chiba（1978）の DTW。帯の制約（Sakoe-Chiba band）を window で指定する。式は自前で書く。

## 規則

- 列は数値の list か tuple。空の列は ValueError。NaN と無限大は ValueError。
- 局所距離は絶対値の差。window は 0 以上の int で、None なら制約なし。window が長さの差より小さい場合は長さの差まで広げる。
- bool は数値として受け付けない（TypeError）。
- dtw_path の同点は、対角・上・左の順で先のものを採る。

## テスト方針

- 同じ列の距離が 0 になることを確認する。
- 時間伸縮した列（同じ列を繰り返す）の距離が 0 になることを確認する。
- window の制約と空列・不正値を検査する。

## 実装での判断

- 帯の判定は |i - j| <= band（インデックス差）。band = max(window, |n - m|)。window が None のときは全体を含む。
- dtw_path の同点は、終点から戻るときに対角・上・左の順で比べ、厳密に小さいものだけで入れ替える（先に見た方を残す）。
- 経路は (a の番号, b の番号) の tuple の list（0 始まり）。戻り値は (float, list)。
- 数値は int と float のみ（bool・numpy 型は TypeError）。float にできない巨大な int と、距離のオーバーフローは ValueError。
- window は int のみ。検査順は a、b（型・空・要素）、window の順。表は (n+1) x (m+1) を確保する O(n*m) の記憶を使う。
