# utf8_text

C++17 で使える、UTF-8 文字列の **文字数（コードポイント数）** と **表示幅** を数えるライブラリです。

日本語の文字列は、バイト数と文字数と表示幅が一致しません。表の列揃えや画面の折り返しで使う数え方を、このライブラリにまとめています。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [utf8-text の設計書](../../../docs/libraries/utf8-text.md) を正本とします。

## できること

- 文字数を数える: `count_codepoints`
- 表示幅を数える（全角は 2、半角は 1）: `display_width`
- コードポイントが全角か判定する: `is_fullwidth`

不正な UTF-8 は例外を投げず、1 バイトを 1 文字として数えます。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/utf8_text.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include <string>

#include "utf8_text.hpp"

int main() {
    namespace u = olj::utf8_text;

    std::string s = "日本語abc";

    std::size_t chars = u::count_codepoints(s);  // 6
    std::size_t width = u::display_width(s);     // 9（全角3文字 × 2 + 半角3文字）
}
```

直接コンパイルする場合:

```bash
c++ -std=c++17 -Iinclude main.cpp -o app
```

## 日本語の別名について

設計書には「文字数を数える」「表示幅を数える」「全角か判定」という日本語の別名がありますが、C++ では日本語の識別子を使いません（コンパイラ依存を避けるため）。

C++ のコードでは、必ず ASCII の名前 `count_codepoints`・`display_width`・`is_fullwidth` を使ってください。

## CMake でビルドする

このディレクトリ自体をビルドする場合:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

サンプル実行ファイルは `utf8_text_example`、テストは `utf8_text_test` です。

## count_codepoints

```cpp
std::size_t count_codepoints(std::string_view s);
```

UTF-8 の先頭バイトで文字の区切りを決め、文字の数を返します。

```cpp
u::count_codepoints("abc");        // 3
u::count_codepoints("あいうえお");  // 5
u::count_codepoints("");           // 0
```

結合文字（濁点の結合形など）は、別の文字として数えます。結合形は対象外です。

## display_width

```cpp
std::size_t display_width(std::string_view s);
```

全角の文字は 2、それ以外は 1 として合計を返します。

```cpp
u::display_width("abc");        // 3
u::display_width("あいうえお");  // 10
u::display_width("ＡＢＣ！？");  // 10（全角英数・記号）
u::display_width("ｱ");          // 1（半角カタカナ）
```

## is_fullwidth

```cpp
bool is_fullwidth(char32_t cp);
```

コードポイントが全角（幅 2）なら `true` を返します。

```cpp
u::is_fullwidth(U'あ');  // true
u::is_fullwidth(U'A');   // false
```

## 全角として扱う範囲

設計書の主要な範囲を全角として扱います。

- ひらがな、カタカナ（`ー` を含む）
- CJK 統合漢字とその拡張、CJK の記号・互換漢字
- ハングル（字母と音節）
- 全角英数・記号（U+FF01〜U+FF60）、全角スペース（U+3000）
- 一部の絵文字の範囲

完全な East Asian Width の表は持ちません。範囲外の文字は半角（幅 1）になります。

## 不正な UTF-8

次の場合は不正として、1 バイトを 1 文字・幅 1 として扱います。

- 続きのバイトが足りない、または続きのバイトの形（10xxxxxx）でない
- 最短の符号化でない（過長）、サロゲート、U+10FFFF を超える

例外は投げません。

```cpp
u::count_codepoints("\xFF");       // 1
u::count_codepoints("\xE3\x81");   // 2（「あ」の途中で切れている）
```

## ファイル構成

```text
utf8_text/
├── CMakeLists.txt
├── README.md
├── include/
│   └── utf8_text.hpp
├── examples/
│   └── main.cpp
└── tests/
    └── test_utf8_text.cpp
```
