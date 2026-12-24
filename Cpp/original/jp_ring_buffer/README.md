# jp_ring_buffer（C++17）

## 要約

容量が固定の先入れ先出し（FIFO）の循環バッファを提供する、C++17 のヘッダライブラリです。
格納領域は構築時に一度だけ確保し、以降は再確保しません。容量を超える push は上書きせず、false を返します。

## 使い方

```cpp
#include "jp_ring_buffer.hpp"

jp_ring_buffer::ring_buffer<int> buf(3);  // 容量 3
buf.push(1);                              // true
buf.push(2);
buf.push(3);
buf.push(4);                              // false（満杯のため値は入らない）
auto v = buf.pop();                       // std::optional<int>{1}
```

日本語の別名 `循環バッファ<T>` は `ring_buffer<T>` と同じ型です。

```cpp
jp_ring_buffer::循環バッファ<int> buf(3);
```

## 公開する関数

| 名前 | 役割 |
| --- | --- |
| `ring_buffer<T>(capacity)` | 容量を指定して作る。0 は `std::invalid_argument` |
| `push(const T&)` | 満杯なら false（値は変えない）、入ったら true |
| `pop()` | 先頭を取り出す。空なら `std::nullopt` |
| `size()` | 要素数 |
| `capacity()` | 容量 |
| `full()` | 満杯かどうか |
| `empty()` | 空かどうか |

push と pop は例外を投げません（T のコピー・ムーブを除く）。

## ビルドと検査

```sh
cmake -S Cpp/original/jp_ring_buffer -B build/jp_ring_buffer
cmake --build build/jp_ring_buffer
ctest --test-dir build/jp_ring_buffer
```

CMake オプション `OLJ_JP_RING_BUFFER_BUILD_TESTS`（既定 ON）でテストをビルドします。
単独で確認するには次を使います。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
    -Iinclude tests/test_jp_ring_buffer.cpp -o test_jp_ring_buffer && ./test_jp_ring_buffer
```

## 他のライブラリへの依存

標準ライブラリ（`<vector>`・`<optional>` など）のみを使います。他のライブラリの include には依存しません。
