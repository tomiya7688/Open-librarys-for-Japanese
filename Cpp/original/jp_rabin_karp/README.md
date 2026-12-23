# jp_rabin_karp

C++17 で使える、UTF-8 文字列から部分文字列を探す小さなヘッダライブラリです。Rabin-Karp のローリングハッシュで候補の位置を絞り、一致の確認は必ず直接の比較で行います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-rabin-karp の設計書](../../../docs/libraries/jp-rabin-karp.md) を正本とします。

## できること

- 一致するすべての開始位置を返す: `find_all(text, pattern)`
- 最初に一致する開始位置を返す: `find_first(text, pattern)`

位置はすべてバイト単位です。重なる一致も、すべて返します。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_rabin_karp.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_rabin_karp.hpp"

#include <iostream>

int main() {
    namespace rk = jp_rabin_karp;

    for (std::size_t pos : rk::find_all("東京大阪東京", "東京")) {
        std::cout << pos << '\n';   // 0 と 12 が出る（バイト位置）
    }

    if (auto first = rk::find_first("東京大阪", "大阪")) {
        std::cout << *first << '\n';  // 6
    }
}
```

## 注意点

- 空のパターンは `std::invalid_argument` を投げます。
- 法（modulus）が 0 または 2^32 以上の場合も `std::invalid_argument` です。
- ハッシュが一致しても、その位置は必ず直接比較で確かめます。そのため、偽の一致は返しません。
- 位置は UTF-8 のバイト位置です。文字数の位置が必要な場合は、別途変換してください。

## テスト

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_rabin_karp.cpp -o test_jp_rabin_karp && ./test_jp_rabin_karp
```

CMake でも、`OLJ_JP_RABIN_KARP_BUILD_TESTS`（既定は ON）でテストをビルドできます。
