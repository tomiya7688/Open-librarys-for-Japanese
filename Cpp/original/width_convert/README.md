# width_convert

C++17 で使える、全角と半角の英数字・記号・空白を相互に変換する小さなヘッダライブラリです。

検索や入力の正規化で、全角と半角をそろえるときに使います。表を持たず、計算だけで変換します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [width-convert の設計書](../../../docs/libraries/width-convert.md) を正本とします。

## できること

- 1 文字の変換: `to_fullwidth(char32_t)`・`to_halfwidth(char32_t)`（`noexcept`）
- 文字列全体の変換: `to_fullwidth(std::u32string)`・`to_halfwidth(std::u32string)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/width_convert.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "width_convert.hpp"

int main() {
    namespace wc = width_convert;

    char32_t a = wc::to_fullwidth(U'A');        // U+FF21（Ａ）
    std::u32string s = wc::to_halfwidth(U"ＡＢＣ１２３");  // U"ABC123"
}
```

直接コンパイルする場合:

```bash
c++ -std=c++17 -Iinclude main.cpp -o app
```

## 変換の規則

- 半角 U+0021〜U+007E と全角 U+FF01〜U+FF5E は 1 対 1 で対応します（差は 0xFEE0）。
- 半角スペース U+0020 と全角スペース U+3000 は対応します。
- カタカナ（半角カタカナを含む）・漢字・ひらがななどは変換せず、そのまま残します。
- 対象外の文字は、そのまま残します。

```cpp
wc::to_fullwidth(U'!');      // U+FF01（！）
wc::to_fullwidth(U' ');      // U+3000（全角空白）
wc::to_halfwidth(U'\u3000'); // U+0020（半角空白）
wc::to_fullwidth(U'ア');     // U+30A2（変換しない）
```

## 関数

```cpp
char32_t to_fullwidth(char32_t cp) noexcept;
char32_t to_halfwidth(char32_t cp) noexcept;
std::u32string to_fullwidth(const std::u32string& s);
std::u32string to_halfwidth(const std::u32string& s);
```

- 1 文字版は例外を投げません（`noexcept`）。
- 文字列版は、入力と同じ長さの新しい文字列を返します。メモリ確保に失敗すると `std::bad_alloc` を投げることがあるため、`noexcept` ではありません。

## CMake でビルドする

このディレクトリ自体をビルドする場合:

```bash
cmake -S . -B build -DOLJ_WIDTH_CONVERT_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

サンプル実行ファイルは `width_convert_example`、テストは `width_convert_test` です。テストを作らない場合は `-DOLJ_WIDTH_CONVERT_BUILD_TESTS=OFF` を指定します。

## 日本語の別名について

C++ では日本語の識別子を使いません（C++ の識別子は ASCII に限るため）。C++ のコードでは、必ず ASCII の名前 `to_fullwidth`・`to_halfwidth` を使ってください。

## ファイル構成

```text
width_convert/
├── CMakeLists.txt
├── README.md
├── include/
│   └── width_convert.hpp
├── examples/
│   └── main.cpp
└── tests/
    └── test_width_convert.cpp
```
