# jp_fenwick

C++17 で使える、Fenwick 木（Binary Indexed Tree）のヘッダライブラリです。数値列への点の加算と、先頭からの和・区間和の問い合わせを、どちらも対数時間で行います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-fenwick の設計書](../../../docs/libraries/jp-fenwick.md) を正本とします。

## できること

- 要素数 n の 0 の列を作る: `fenwick_tree(n)`（日本語の別名 `構築(n)`）
- 位置に値を加える: `add(i, delta)`（別名 `加算`）
- 位置 0 から i までの和を返す: `prefix_sum(i)`（別名 `先頭の和`）
- 位置 l から r までの和を返す: `range_sum(l, r)`（別名 `区間和`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_fenwick.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_fenwick.hpp"

#include <cstdio>

int main() {
    namespace fw = jp_fenwick;

    fw::fenwick_tree tree = fw::構築(6);  // 要素数 6 の 0 の列
    tree.add(0, 3);
    tree.add(2, 4);
    long long a = tree.prefix_sum(2);     // 7
    long long b = tree.range_sum(1, 2);   // 4
    fw::加算(tree, 4, -1);                // 位置 4 に -1 を加える
    long long c = fw::区間和(tree, 0, 4); // 6
    std::printf("%lld %lld %lld\n", a, b, c);
}
```

## 規則

- 名前空間は `jp_fenwick` です。位置は 0 始まりで、両端を含みます。
- 値は `long long` です。和はオーバーフローを検査し、範囲を超えると `std::overflow_error` を投げます。
- 範囲外の位置は `std::out_of_range` を投げます。`range_sum` で `l > r` のときは `std::invalid_argument` を投げます。
- `add` は、書き込む前にすべての新しい値を検査します。例外が出ても木の内容は変わりません。
- 日本語の別名（`構築`・`加算`・`先頭の和`・`区間和`）は、同名の `inline` 関数です。UTF-8 の識別子を使うため、対応するコンパイラが必要です。
- 所有権は内部の `std::vector` だけです。生ポインタの `new` / `delete` は使いません。コピーと移動は既定の動作です。

## 計算量

- `add`: O(log n)
- `prefix_sum`: O(log n)
- `range_sum`: O(log n)
- 作成: O(n)

## 対象外

- 要素の代入や、最小値・最大値などの別の結合則の演算は扱いません（和だけです）。
- 2 次元の Fenwick 木は作りません。
- 要素数や値の範囲を広げるための多倍長整数は使いません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 乱数の加算と問い合わせの列で、総当たりの和と一致する
- 範囲外の位置と `l > r` で、規定の例外を投げる
- 和が溢れるとき `std::overflow_error` を投げ、例外の後も木の内容が変わらない
- 初期値は 0 で、負の値の加算も正しく扱う

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_fenwick.cpp -o test_jp_fenwick
./test_jp_fenwick
```

## 出典

- Fenwick, P. M. "A new data structure for cumulative frequency tables" (1994)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
