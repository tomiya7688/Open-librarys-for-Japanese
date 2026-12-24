# jp_elias_gamma

C++17 で使える、Elias γ 符号（正の整数の可変長符号）の符号化と復号を行う小さなヘッダライブラリです。小さい値ほど短い符号になります。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-elias-gamma の設計書](../../../docs/libraries/jp-elias-gamma.md) を正本とします。

## できること

- 正の整数の列を符号化し、ビットを詰めたバイト列を得る: `jp_elias_gamma::gamma_encode(values)`（日本語の別名: `ガンマ符号化(values)`）
- バイト列から、指定した個数の値を取り出す: `jp_elias_gamma::gamma_decode(bytes, count)`（日本語の別名: `ガンマ復号(bytes, count)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_elias_gamma.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_elias_gamma.hpp"

#include <cstdint>
#include <vector>

int main() {
    namespace eg = jp_elias_gamma;

    // 1 → 1、2 → 010、3 → 011、4 → 00100 の順に詰める
    std::vector<std::uint64_t> values = {1, 2, 3, 4};
    std::vector<std::uint8_t> bytes = eg::gamma_encode(values);   // 0xA6 0x40
    std::vector<std::uint64_t> back = eg::gamma_decode(bytes, 4); // {1, 2, 3, 4}
    auto same = eg::ガンマ復号(bytes, 4);                         // 日本語の別名
}
```

## 規則

- 値は 1 以上の `std::uint64_t` です。0 を含むと `std::invalid_argument` を投げます。
- 符号は、値の二進表記の先頭の 1 を除いたビット数 n だけ 0 を書き、続けて値の二進表記（先頭の 1 を含む n + 1 ビット）を書きます。
- ビットは各バイトの上位ビットから順に詰め、末尾の余りは 0 で埋めます。
- `gamma_decode` は、bytes が足りない場合に `std::invalid_argument` を投げます。64 ビットを超える符号も同じく `std::invalid_argument` です。
- 末尾の余りのビットは無視します。
- 日本語の別名は、同名の `inline` 関数として提供します。

## 計算量

- 符号化・復号とも、値の総ビット数に比例します（O(総ビット数)）。

## 対象外

- 0 を含む値の列（γ 符号は 1 以上が対象です）。
- 壊れた符号の検出（bytes が符号として正しいことは前提です）。
