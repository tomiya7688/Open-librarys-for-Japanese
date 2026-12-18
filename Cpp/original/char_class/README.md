# char_class

C++17 で使える、1 文字（Unicode のコードポイント）の **文字の種類** を判定する小さなヘッダライブラリです。

ひらがな・カタカナ・漢字・全角英数記号・半角カタカナ・ASCII のどれかを判定できます。文章を文字の種類で区切ったり、フィルタしたりするときに使います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [char-class の設計書](../../../docs/libraries/char-class.md) を正本とします。

## できること

- 文字の種類を求める: `classify`（列挙型 `CharClass` を返す）
- 種類ごとの判定: `is_hiragana`・`is_katakana`・`is_kanji`・`is_fullwidth_ascii`

判定はすべて範囲の表だけで行い、例外は投げません（`noexcept`）。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/char_class.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "char_class.hpp"

int main() {
    namespace cc = char_class;

    bool hira = cc::is_hiragana(U'あ');          // true
    cc::CharClass c = cc::classify(U'日');       // CharClass::Kanji
}
```

直接コンパイルする場合:

```bash
c++ -std=c++17 -Iinclude main.cpp -o app
```

## 日本語の別名について

設計書には「ひらがなか」「カタカナか」などの日本語の別名がありますが、C++ では日本語の識別子を使いません（C++ の識別子は ASCII に限るため）。

C++ のコードでは、必ず ASCII の名前 `classify`・`is_hiragana`・`is_katakana`・`is_kanji`・`is_fullwidth_ascii` を使ってください。

## CMake でビルドする

このディレクトリ自体をビルドする場合:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

サンプル実行ファイルは `char_class_example`、テストは `char_class_test` です。

## CharClass

```cpp
namespace char_class {
enum class CharClass {
    Hiragana,           // ひらがな
    Katakana,           // カタカナ（「ー」「・」を含む）
    Kanji,              // 漢字（CJK 統合漢字と拡張 A）
    FullwidthAscii,     // 全角英数記号
    HalfwidthKatakana,  // 半角カタカナ
    Ascii,              // ASCII（U+0021〜U+007E）
    Other,              // どれにも当てはまらない文字・範囲外
};
}
```

## classify

```cpp
CharClass classify(char32_t cp) noexcept;
```

コードポイントの種類を範囲表で判定して返します。

```cpp
cc::classify(U'a');   // Ascii
cc::classify(U'あ');  // Hiragana
cc::classify(U'ア');  // Katakana
cc::classify(U'ー');  // Katakana（長音記号）
cc::classify(U'日');  // Kanji
cc::classify(U'Ａ');  // FullwidthAscii
cc::classify(U'ｱ');   // HalfwidthKatakana
cc::classify(U' ');   // Other（空白は ASCII の範囲外）
```

## is_hiragana・is_katakana・is_kanji・is_fullwidth_ascii

```cpp
bool is_hiragana(char32_t cp) noexcept;
bool is_katakana(char32_t cp) noexcept;
bool is_kanji(char32_t cp) noexcept;
bool is_fullwidth_ascii(char32_t cp) noexcept;
```

それぞれ、コードポイントがその種類なら `true` を返します。

- `is_katakana` は半角カタカナも含みます。
- `is_kanji` は CJK 統合漢字と CJK 拡張 A を含みます。

```cpp
cc::is_katakana(U'ー');  // true（長音記号はカタカナ）
cc::is_katakana(U'ｱ');   // true（半角カタカナ）
cc::is_hiragana(U'ー');  // false
cc::is_fullwidth_ascii(U'！');  // true
```

## 判定の範囲

| 種類 | コードポイントの範囲 |
| --- | --- |
| `Hiragana` | U+3040〜U+309F |
| `Katakana` | U+30A0〜U+30FF（「・」U+30FB と「ー」U+30FC を含む） |
| `HalfwidthKatakana` | U+FF65〜U+FF9F |
| `Kanji` | U+4E00〜U+9FFF（CJK 統合漢字）、U+3400〜U+4DBF（CJK 拡張 A） |
| `FullwidthAscii` | U+FF01〜U+FF5E |
| `Ascii` | U+0021〜U+007E |
| `Other` | 上の範囲のどれにも入らない値。U+10FFFF を超える値を含む |

範囲は設計書の主要な範囲に限ります。完全な文字の属性の表ではありません。

## ファイル構成

```text
char_class/
├── CMakeLists.txt
├── README.md
├── include/
│   └── char_class.hpp
├── examples/
│   └── main.cpp
└── tests/
    └── test_char_class.cpp
```
