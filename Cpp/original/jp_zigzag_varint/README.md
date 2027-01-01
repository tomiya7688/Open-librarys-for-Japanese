# jp_zigzag_varint

C++17 で使える、整数の ZigZag 符号化と LEB128 の可変長整数を扱う小さなヘッダライブラリです。負の数も短く表せ、小さい値ほど短いバイト列になります。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-zigzag-varint の設計書](../../../docs/libraries/jp-zigzag-varint.md) を正本とします。

## できること

- 符号付き 64 ビットを符号なし 64 ビットへ写す: `zigzag_encode(v)`（別名: `ジグザグ符号化(v)`）
- ZigZag の逆写像: `zigzag_decode(u)`（別名: `ジグザグ復号(u)`）
- 符号なし 64 ビットの列を LEB128 のバイト列にする: `varint_encode(values)`（別名: `可変長整数符号化(values)`）
- LEB128 のバイト列から個数を指定して取り出す: `varint_decode(bytes, count)`（別名: `可変長整数復号(bytes, count)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_zigzag_varint.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_zigzag_varint.hpp"

#include <cstdint>
#include <vector>

int main() {
    namespace zv = jp_zigzag_varint;

    std::uint64_t u = zv::zigzag_encode(-1);          // 1
    std::vector<std::uint8_t> bytes =
        zv::varint_encode({0U, 300U});                // 00 AC 02
    std::vector<std::uint64_t> values =
        zv::varint_decode(bytes, 2);                  // {0, 300}
    std::int64_t v = zv::ジグザグ復号(u);             // -1
}
```

## 規則

- ZigZag は符号付き 64 ビットの全範囲（INT64_MIN を含む）で可逆です。
- `varint_encode` は値の列を連結します。値の間に区切りは入らないため、取り出す個数は `varint_decode` の `count` で与えます。
- `varint_decode` は次の場合に `std::invalid_argument` を投げます。
  - 入力が途中で終わる場合
  - 1 つの値が 10 バイトを超える場合
  - 10 バイト目が 64 ビットに収まらない場合
- 日本語の別名は、同名の `inline` 関数として提供します。

## 計算量と記憶量

- 符号化・復号: 値の個数とバイト数に比例します。
- 追加の記憶量: 出力の `std::vector`。復号の確保量は入力のバイト数が上限です。

## 対象外

- 符号付きの LEB128（SLEB128）や、区切りを含む形式は扱いません。
- ストリームへの入出力は扱いません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

既知の符号化（0 → 00、-1 → 01、1 → 02、300 → AC 02）、INT64_MIN・UINT64_MAX を含む往復一致、固定 seed の乱数による往復一致、例外、日本語の別名の一致を検査します。

## 出典

ZigZag 符号化と LEB128 は、公開された仕様（Protocol Buffers と DWARF の記述）の方式です。コードは仕様の式から自前で書いています。
