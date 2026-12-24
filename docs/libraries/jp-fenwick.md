# jp_fenwick（C++17）

## 要約

Fenwick 木（Binary Indexed Tree）で、点の加算と区間和を対数時間で行う C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 17742件）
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

- 日本語の別名は同名の inline 関数（UTF-8 の識別子）。加算・先頭の和・区間和は第 1 引数に fenwick_tree を取る。構築は fenwick_tree を返す。
- コンストラクタは explicit。要素数が size_t の最大値なら std::length_error。要素数 0 の木は作れる。位置が範囲外なら std::out_of_range。
- add は署名を変えないため、clang-tidy の bugprone-easily-swappable-parameters を NOLINT で抑制した（理由をヘッダに記載）。
- add は書き込み前に担当する全添字の新しい値を検査し、オーバーフロー時は木が変わらない（強い例外保証）。
- range_sum は prefix_sum(r) - prefix_sum(l-1) で求める。途中の先頭の和が範囲を超えると、結果が収まる場合も overflow_error になる（実装上の制限）。
- 公開は設計書の 4 関数のみ。
