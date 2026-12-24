# jp_crc32

C++17 で使える、CRC-32（IEEE 802.3 の多項式）を計算する小さなヘッダライブラリです。表は初回に計算して保持し、以後の計算で使い回します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-crc32 の設計書](../../../docs/libraries/jp-crc32.md) を正本とします。

## できること

- バイト列の CRC-32 を求める: `jp_crc32::crc32(data)`（日本語の別名: `巡回冗長検査32(data)`）
- 途中の値に続きのデータを加えて更新する: `jp_crc32::crc32_update(crc, data)`（日本語の別名: `巡回冗長検査32更新(crc, data)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ（`<string_view>` などを使用）
- 外部依存なし

## 一番簡単な使い方

`include/jp_crc32.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_crc32.hpp"

#include <cstdint>
#include <string_view>

int main() {
    // "123456789" の検査値は 0xCBF43926
    std::uint32_t a = jp_crc32::crc32(std::string_view("123456789"));

    // 分割して更新しても、一括の値と同じになる
    std::uint32_t b = jp_crc32::crc32_update(jp_crc32::crc32("hello, "), "world");
    std::uint32_t c = jp_crc32::巡回冗長検査32("hello, world");  // b と同じ値
}
```

## 規則

- 入力は `std::string_view` のバイト列です。空の入力の値は 0 です。
- 例外は投げません。
- 反射多項式 0xEDB88320、初期値 0xFFFFFFFF、最終 XOR 0xFFFFFFFF で計算します。

## テスト

CMake の既定では、テストと例をビルドします。`OLJ_JP_CRC32_BUILD_TESTS` を OFF にすると、テストを外せます。

```sh
cmake -S . -B build -DOLJ_JP_CRC32_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

テストは "123456789" の値、空の入力、分割更新と一括の一致、日本語の別名の一致を検査します。
