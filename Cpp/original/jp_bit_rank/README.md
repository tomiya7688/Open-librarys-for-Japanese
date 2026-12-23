# jp_bit_rank

C++17 で使える、ビット列の rank（先頭からの 1 の個数）と select（k 番目の 1 の位置）を答える小さなヘッダライブラリです。64 ビットのブロックごとに 1 の個数の累積表を持ち、ブロック内は数え上げで答えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-bit-rank の設計書](../../../docs/libraries/jp-bit-rank.md) を正本とします。

## できること

- ビット列から補助の表を作る: `jp_bit_rank::bit_rank(bits)`（日本語の別名: `構築(bits)`）
- 位置 0 から i - 1 までの 1 の個数を返す: `rank1(i)`（別名: `一の個数(rank, i)`）
- k 番目（0 始まり）の 1 の位置を返す: `select1(k)`（別名: `k番目の一(rank, k)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_bit_rank.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_bit_rank.hpp"

#include <cstddef>
#include <vector>

int main() {
    namespace br = jp_bit_rank;

    std::vector<bool> bits = {true, false, true, true, false, false, true};
    br::bit_rank rank(bits);
    std::size_t a = rank.rank1(4);     // 3（位置 0 から 3 までの 1 は 3 個）
    std::size_t b = rank.select1(2);   // 3（2 番目の 1 は位置 3）
    std::size_t c = br::一の個数(rank, 7);  // 4（全体の 1 の個数）
}
```

## 規則

- 名前空間は `jp_bit_rank` です。入力は `std::vector<bool>` で、`true` を 1、`false` を 0 とみなします。
- 構築後のビット列は変更できません（静的な構造）。元のビット列は保持せず、詰め直した表だけを持ちます。
- ブロック幅は 64 ビットです。
- `rank1(i)` は `i` が 0 以上ビット列の長さ以下のとき有効です。長さより大きい場合は `std::out_of_range` を投げます。
- `select1(k)` は `k` が 1 の総数より小さいとき有効です。`k` が 1 の総数以上なら `std::out_of_range` を投げます。
- 長さ 0 のビット列も作れます。その場合 `rank1(0)` は 0 で、`select1` は必ず範囲外になります。
- 日本語の別名は、同名の `inline` 関数として提供します。`1 の個数` は数字の 1 と紛らわしいため「一の個数」、`k 番目の 1` は識別子が数字で始められないため「k番目の一」としています。
- 所有権は標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量と記憶量

- 構築: O(n)（n はビット列の長さ）
- `rank1`: O(1)（ブロック内は 64 ビットの数え上げ）
- `select1`: O(log(n / 64) + 64)（累積表の二分探索と、ブロック内の走査）
- 追加の記憶量: ビット列の 1/64 程度の累積表と、詰め直したビット列

## 対象外

- 構築後のビット列の変更（更新）は対応しません。
- 大きなビット列向けの、ブロックを二段に分けた表（Jacobson の多段の表）は実装していません。
- 圧縮表現（ビットベクトルの圧縮や wavelet tree など）は作りません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- `rank1` と `select1` が、総当たりで数えた結果と一致する
- 長さ 0 の列、全部 0 の列、全部 1 の列を扱える
- 63・64・65・128 ビットなどブロック境界をまたぐ列で一致する
- 乱数で作った列（種を固定）で一致する
- 範囲外の `rank1` と `select1` が `std::out_of_range` を投げる
- 日本語の別名が、本来の関数と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_bit_rank.cpp -o test_jp_bit_rank
./test_jp_bit_rank
```

## 出典

- Jacobson, G. "Space-efficient Static Trees and Graphs" (1989)

出典の rank と select の考え方だけを参考に、ブロック単位の表を自前で書いています。既存の実装のコードは読んでいません。
