# jp_fenwick（C++17）

## 要約

Fenwick 木（Binary Indexed Tree）で、点の加算と区間和を対数時間で行う C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

数値列に対して、値の更新と先頭からの和の問い合わせを、どちらも対数時間で行うための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `fenwick_tree(std::size_t n)` | `構築` | 要素数 n の 0 の列を作る |
| `add(std::size_t i, long long delta)` | `加算` | 位置 i（0 始まり）に値を加える |
| `prefix_sum(std::size_t i)` | `先頭の和` | 位置 0 から i までの和（両端を含む）を返す |
| `range_sum(std::size_t l, std::size_t r)` | `区間和` | 位置 l から r までの和（両端を含む）を返す |

## 出典と方針

- Fenwick（1994）の Binary Indexed Tree。ソースは自前で書く。

## 規則

- 範囲外の位置は std::out_of_range。l > r は std::invalid_argument。
- 和はオーバーフローを検査し、範囲外は std::overflow_error。
- 所有権は内部の vector のみ。コピーは既定の動作。

## テスト方針

- 総当たりの和と、ランダムな操作列で比べる。
- 範囲外とオーバーフローの検査。
- ASan・UBSan 付きで通す。

## 実装での判断

- （実装後に記入します）
