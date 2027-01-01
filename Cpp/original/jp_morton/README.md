# jp_morton（C++17）

二次元の座標を Z 順（Morton 符号）の一つの 64 ビット整数に変換するヘッダライブラリです。

## 概要

- `include/jp_morton.hpp` だけを include すれば使えます。
- 座標の近さを保ったまま一次元に並べられるので、空間の索引に使えます。
- 例外は投げません。他のライブラリの include には依存しません。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `morton_encode2(x, y)` | `モートン符号化2` | 32 ビットずつの座標から 64 ビットの符号を返す |
| `morton_decode2(code)` | `モートン復号2` | 符号から `(x, y)` を返す |

- `x` は符号の偶数ビット、`y` は奇数ビットになります。
- `(1,0)` は `1`、`(0,1)` は `2`、`(1,1)` は `3` になります。

## 使い方

```cpp
#include <cstdint>
#include <utility>

#include "jp_morton.hpp"

std::uint64_t code = morton_encode2(3u, 5u);
std::pair<std::uint32_t, std::uint32_t> xy = morton_decode2(code);
// xy.first == 3、xy.second == 5
```

日本語の別名も同じ結果になります。

```cpp
std::uint64_t code = モートン符号化2(3u, 5u);
auto xy = モートン復号2(code);
```

## ビルドとテスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストを作らない場合は `-DOLJ_JP_MORTON_BUILD_TESTS=OFF` を指定します（既定は ON）。

直接コンパイルする場合は次のとおりです。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_morton.cpp -o test_jp_morton
./test_jp_morton
```

## 設計書

- [jp_morton の設計書](../../../docs/libraries/jp-morton.md)
