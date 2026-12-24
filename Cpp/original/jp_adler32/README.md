# jp_adler32

C++17 で使える、Adler-32 のチェックサムを計算する小さなヘッダライブラリです。バイト列を二つの和（a と b）で表し、法 65521 で計算します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-adler32 の設計書](../../../docs/libraries/jp-adler32.md) を正本とします。

## できること

- バイト列全体の Adler-32 を返す: `jp_adler32::adler32(data)`（日本語の別名: `アドラー32(data)`）
- 前回の値に続けて計算する: `adler32_update(adler, data)`（日本語の別名: `アドラー32更新(adler, data)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_adler32.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_adler32.hpp"

#include <cstdint>
#include <string_view>

int main() {
    namespace ad = jp_adler32;

    std::string_view text = "Wikipedia";
    std::uint32_t a = ad::adler32(text);          // 0x11E60398
    std::uint32_t head = ad::adler32_update(1U, text.substr(0, 4));
    std::uint32_t b = ad::adler32_update(head, text.substr(4));  // a と同じ値
    std::uint32_t c = ad::アドラー32(text);        // 日本語の別名（a と同じ値）
}
```

## 規則

- 名前空間は `jp_adler32` です。入力は `std::string_view` で、バイトは `unsigned char` として加算します。
- 値は `std::uint32_t` で、`(b << 16) | a` です。空入力の値は 1 です。
- `adler32(data)` は `adler32_update(1, data)` と一致します。
- 法の計算は 5552 バイトごとに区切って行い、32 ビットの和が溢れないようにしています。
- 例外は投げません。
- 日本語の別名は、同名の `inline` 関数として提供します。`アドラー32更新` は `adler32_update` に対応します。

## 計算量と記憶量

- 計算量: O(n)（n はバイト列の長さ）
- 追加の記憶量: なし

## 対象外

- ストリームへの入出力や、ファイルの読み込みは行いません。
- Adler-32 以外のチェックサム（CRC など）は対象外です。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 空入力は 1 になる
- 既知の値（"a"・"abc"・"Wikipedia"）と一致する
- 分割して `adler32_update` で更新した値が、一括計算と一致する
- 10 万バイトの擬似乱数の入力で、法を毎回取る素朴な実装と一致する（法の区切りをまたぐ）
- 日本語の別名が、本来の関数と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_adler32.cpp -o test_jp_adler32
./test_jp_adler32
```

## 出典

- RFC 1950（ZLIB Compressed Data Format Specification）の Adler-32 の定義

式とアルゴリズムは公開された記述から自前で書いています。既存の実装のコードは読んでいません。
