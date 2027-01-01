# jp_rle

C++17 で使える、ランレングス符号化（同じ値の連続を（値, 長さ）で表す圧縮）のヘッダライブラリです。値の型はテンプレートで、`char` や `std::uint8_t` などの等値比較できる型を扱えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-rle の設計書](../../../docs/libraries/jp-rle.md) を正本とします。

## できること

- 列を（値, 長さ）の列にする: `jp_rle::rle_encode(data)`（日本語の別名: `ランレングス符号化(data)`）
- （値, 長さ）の列を元の列に戻す: `jp_rle::rle_decode(runs)`（日本語の別名: `ランレングス復号(runs)`）

符号化の結果は、同じ値の連続を必ず 1 つの run にまとめます。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_rle.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_rle.hpp"

#include <vector>

int main() {
    const std::vector<char> data = {'a', 'a', 'b'};
    const auto runs = jp_rle::rle_encode(data);      // (a,2), (b,1)
    const auto restored = jp_rle::rle_decode(runs);  // a a b
    return restored == data ? 0 : 1;
}
```

## 例外

- 長さ 0 の run を復号すると `std::invalid_argument` を投げます。
- 復号の合計長が `std::size_t` の上限を超えると `std::length_error` を投げます。

## テスト・例の実行

CMake を使う場合は、オプション `OLJ_JP_RLE_BUILD_TESTS`（既定 ON）でテストをビルドします。

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

`examples/main.cpp` は使い方の例です。

## 注意

- 他のライブラリには依存しません。
- 値の型は `==` で比較できる必要があります。
