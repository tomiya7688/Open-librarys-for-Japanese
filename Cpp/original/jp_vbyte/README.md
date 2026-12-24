# jp_vbyte

C++17 で使える、符号なし整数の列を可変長バイト（VByte）で符号化・復号する小さなヘッダライブラリです。7 ビットずつ下位から並べ、最上位ビットを継続フラグにします。小さい数ほど少ないバイトで表されます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-vbyte の設計書](../../../docs/libraries/jp-vbyte.md) を正本とします。

## できること

- 値の列をバイトの列にする: `jp_vbyte::vbyte_encode(values)`（日本語の別名: `可変長符号化(values)`）
- バイトの列を値の列に戻す: `jp_vbyte::vbyte_decode(bytes)`（日本語の別名: `可変長復号(bytes)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_vbyte.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_vbyte.hpp"

#include <cstdint>
#include <vector>

int main() {
    const std::vector<std::uint64_t> values = {0, 127, 128};
    // 128 は 0x80 0x01 の 2 バイトになる
    const std::vector<std::uint8_t> bytes = jp_vbyte::vbyte_encode(values);
    const std::vector<std::uint64_t> back = jp_vbyte::vbyte_decode(bytes);
    return back == values ? 0 : 1;
}
```

## 規則

- 符号化の結果は `std::vector<std::uint8_t>` です。
- 復号の途中で入力が切れている場合は `std::invalid_argument` を送出します。
- 1 つの値が 10 バイトを超える並び、または 64 ビットを超える値は `std::invalid_argument` を送出します。
- 空の入力を復号すると、空の列を返します。

## 試す

テストと例は CMake でビルドできます。

```sh
cmake -S . -B build -DOLJ_JP_VBYTE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

単独で確かめる場合は次のコマンドを使います。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_vbyte.cpp -o test_jp_vbyte
./test_jp_vbyte
```

## 注意

- 符号化は値の列をそのまま順に並べるだけで、差分や圧縮の前処理は行いません。
- 本ライブラリは他のライブラリの include に依存しません。
