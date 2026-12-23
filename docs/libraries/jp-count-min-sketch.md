# jp_count_min_sketch（C++17）

## 要約

Count-Min Sketch で、文字列の出現回数を少ないメモリで近似して数えるライブラリです。推定は真の値以上になります。

## 状態

- 文書の状態: 実装済み（テスト通過: 14 checks）
- 最終確認日: 2026-12-23

## 目的

公開された研究手法を、外部の辞書や形態素解析に頼らずに、日本語の文字列に使うための実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `count_min_sketch::add(bytes, count)` | void | 文字列の出現回数を加える |
| `count_min_sketch::estimate(bytes)` | std::uint64_t | 推定の出現回数（真の値以上） |
| `count_min_sketch(width, depth)` | - | 幅と深さで作る。0 のときは例外 |

## 出典と方針

- 出典: Cormode & Muthukrishnan, "An improved data stream summary: the count-min sketch and its applications" (2005)
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- width と depth は 1 以上。0 のときは std::invalid_argument です。
- ハッシュは FNV-1a の 64 ビット版を depth 個の種で作り、行ごとに位置を決めます。
- 所有権は標準コンテナだけを使い、生ポインタは使いません。

## テスト方針

- 推定が真の値以上であること。
- 大量に入れても、誤差が幅と件数の目安の範囲に入ること（固定シードで確認）。
- ASan・UBSan と clang-tidy の検査を通すこと。

## 実装での判断

- ハッシュは FNV-1a の 64 ビット版です。行 r の種は r を 8 バイトで先頭に混ぜ、列は hash % width で決めます。
- width × depth が size_t に収まらない場合は std::length_error を投げます（設計書の invalid_argument は 0 のときだけ）。
- 計数値は UINT64_MAX で飽和させます（設計書に規定がないための判断）。
- 誤差テストは、幅 2048・深さ 5・5000 キー（総件数 52776）で、目安 70.0 を超えるキーが 0 件であることを固定シードで確かめます。余裕があるため、テストの厳しさは弱めです。
