# jp_sparse_table

C++17 で使える、静的な数値列の区間最小を定数時間で答える小さなヘッダライブラリです。構築時に長さ 2^k の区間の最小を前計算し（Sparse table）、問い合わせでは重なる 2 つの区間で覆って答えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-sparse-table の設計書](../../../docs/libraries/jp-sparse-table.md) を正本とします。

## できること

- 数値列から区間最小の表を作る: `sparse_table<T>(values)`（日本語の別名は `構築(values)`）
- 位置 l から r までの最小値（両端を含む）を返す: `range_min(l, r)`（日本語の別名は `区間最小(l, r)`）
- 列の大きさを返す: `size()`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_sparse_table.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_sparse_table.hpp"

#include <vector>

int main() {
    namespace st_lib = jp_sparse_table;

    const std::vector<int> values = {5, 2, 8, 1, 9, 3};
    st_lib::sparse_table<int> table(values);  // 前処理は O(n log n)
    int a = table.range_min(0, 1);            // 2
    int b = table.区間最小(2, 4);              // 1（日本語の別名）
    auto t2 = st_lib::構築(values);            // 型を省略して作る
}
```

## 規則

- 名前空間は `jp_sparse_table` です。値の型 `T` は比較（`<`）ができ、コピーできる必要があります。
- 空の列は構築できず、`std::invalid_argument` を投げます。
- 範囲外（`r >= size()`）や `l > r` の問い合わせは、`std::out_of_range` を投げます。
- 値は構築後に変更できません（静的な構造）。
- `range_min` は、表の中の値への `const T&` を返します。返された参照は、その表が生きている間だけ有効です。
- 同じ値が複数ある区間では、どの位置の値を返しても値は同じです。
- 所有権は標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量

- 構築: O(n log n) の時間と、O(n log n) 個の `T` のメモリ
- 問い合わせ: O(1)（区間の長さから段を表で引く）

## 対象外

- 区間の和や最大など、最小以外の演算は扱いません。
- 値の更新（点の変更）は扱いません。変更が必要なら、作り直してください。
- 疎な表の省メモリ化（block decomposition など）は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 固定の列で、いくつかの区間の最小が手で求めた値と一致する
- 大きさ 1 から 40 までの乱数の列で、全部の `(l, r)` の組が総当たりの最小と一致する
- 大きめの列で、ランダムな区間の最小が総当たりの最小と一致する
- 文字列の列と、日本語の別名（`構築`・`区間最小`）が、同じ結果になる
- 空の列、範囲外、`l > r` で、規則どおりの例外が投げられる

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_sparse_table.cpp -o test_jp_sparse_table
./test_jp_sparse_table
```

## 出典

- Bender, M. A., & Farach-Colton, M. "The LCA Problem Revisited" (2000)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
