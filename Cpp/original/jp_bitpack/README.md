# jp_bitpack（C++17）

指定したビット幅で整数の列を詰めて書き、読み出す C++17 のヘッダライブラリです。

設計書: [docs/libraries/jp-bitpack.md](../../../docs/libraries/jp-bitpack.md)

## 使い方

ヘッダ `include/jp_bitpack.hpp` を取り込みます。他のライブラリには依存しません。

```cpp
#include "jp_bitpack.hpp"

std::vector<std::uint64_t> values = {1, 2};
std::vector<std::uint8_t> bytes = jp_bitpack::bitpack_encode(values, 4);  // 0x12
std::vector<std::uint64_t> back = jp_bitpack::bitpack_decode(bytes, 4, 2); // {1, 2}
```

日本語の別名もあります（同じ結果になります）。

- `ビット詰め(values, width)` は `bitpack_encode` と同じ
- `ビット展開(bytes, width, count)` は `bitpack_decode` と同じ

## 関数

| 関数 | 役割 |
| --- | --- |
| `bitpack_encode(values, width)` | 幅 width（1〜64）で詰めた bytes を返す |
| `bitpack_decode(bytes, width, count)` | bytes から count 個の値を取り出す |

## 詰め方

- 各値を上位ビットから順に詰めます（ビッグエンディアンのビット順）。
- 最後のバイトの余ったビットは 0 にします。
- 例: 幅 4 で 1, 2 を詰めると `0001 0010`、つまり `0x12` になります。

## 例外

| 条件 | 例外 |
| --- | --- |
| width が 1 未満または 64 より大きい | `std::invalid_argument` |
| 値が width ビットに収まらない | `std::out_of_range` |
| bytes が count 個分に足りない | `std::invalid_argument` |

## ビルドと検査

```sh
cmake -S . -B build -DOLJ_JP_BITPACK_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

テストを作らない場合は `-DOLJ_JP_BITPACK_BUILD_TESTS=OFF` を指定します。
