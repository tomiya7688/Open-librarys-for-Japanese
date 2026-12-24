# jp_sparse_table（C++17）

## 要約

Sparse table で、静的な数値列の区間最小値を定数時間で答える C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 66件）
- 最終確認日: 2026-12-23

## 目的

一度作った数値列に対して、区間の最小値を何度も問い合わせるための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `sparse_table(const std::vector<T>& values)` | `構築` | 前処理（O(n log n)）を行う |
| `range_min(std::size_t l, std::size_t r)` | `区間最小` | 位置 l から r までの最小値を返す（両端を含む） |

## 出典と方針

- Bender と Farach-Colton（2000）の RMQ の基本形（sparse table）。ソースは自前で書く。

## 規則

- 値の型 T は比較可能で、コピーできること。空の列は構築できず std::invalid_argument。
- 範囲外や l > r は std::out_of_range。
- 値は変更できない（静的な構造）。

## テスト方針

- 総当たりの最小値と、ランダムな問い合わせで比べる。
- 空と範囲外の検査。
- ASan・UBSan 付きで通す。

## 実装での判断

- 公開形は template<typename T> class sparse_table。sparse_table(values) のコンストラクタは CTAD で型推論できる。
- range_min(l, r) はメンバ関数で、戻り値は const T&（表が生きている間だけ有効）。日本語の別名 構築(values) は sparse_table<T> を返す inline 関数テンプレート。区間最小(l, r) はメンバ関数に転送する。
- 長さから段を求めるため log 表（O(n) メモリ）を構築時に作り、問い合わせを O(1) にする。段の数は floor(log2 n)+1。
- 範囲外・r >= size()・l > r は std::out_of_range。空の列は std::invalid_argument。同値のときの戻り値はどちらの位置の値でも同じ。
