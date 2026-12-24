# jp_fnv1a（C++17）

FNV-1a の 64 ビット・32 ビットのハッシュ値を計算する C++17 のヘッダライブラリです。他のライブラリには依存しません。

設計は [docs/libraries/jp-fnv1a.md](../../../docs/libraries/jp-fnv1a.md) を参照してください。

## 使い方

```cpp
#include "jp_fnv1a.hpp"

std::uint64_t h64 = jp_fnv1a::fnv1a_64("a");   // 0xaf63dc4c8601ec8c
std::uint32_t h32 = jp_fnv1a::fnv1a_32("a");   // 0xe40c292c

// 日本語の別名（同じ値を返す）
std::uint64_t k64 = jp_fnv1a::FNV1a64("a");
std::uint32_t k32 = jp_fnv1a::FNV1a32("a");
```

入力は `std::string_view` です。空の入力では、各オフセット基底（32 ビットは `0x811c9dc5`、64 ビットは `0xcbf29ce484222325`）を返します。例外は投げません。

## 関数

| 関数 | 日本語の別名 | 戻り値 |
| --- | --- | --- |
| `fnv1a_64(data)` | `FNV1a64` | 64 ビットのハッシュ値 |
| `fnv1a_32(data)` | `FNV1a32` | 32 ビットのハッシュ値 |

## ビルドと試験

```sh
cmake -S . -B build -DOLJ_JP_FNV1A_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

`OLJ_JP_FNV1A_BUILD_TESTS` の既定値は ON です。例は `jp_fnv1a_example`、試験は `jp_fnv1a_test` として作られます。

## 注意

- ハッシュ値は表現用の値であり、暗号学的な強度はありません。
- 同じ入力からは常に同じ値を返します。
