# utf8_validate

C++17 で使える、バイト列が正しい UTF-8 かどうかを検査する小さなヘッダライブラリです。

検査だけを行います。文字数や表示幅の計算は [utf8_text](../utf8_text/README.md) の役割です。文字を数える前に、このライブラリで列を検査できます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [utf8-validate の設計書](../../../docs/libraries/utf8-validate.md) を正本とします。

## できること

- 正しい UTF-8 かどうかの判定: `is_valid_utf8(bytes)`
- 最初に不正な文字の先頭バイトの位置: `first_error_offset(bytes)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/utf8_validate.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "utf8_validate.hpp"

#include <string_view>

int main() {
    namespace uv = utf8_validate;

    bool ok = uv::is_valid_utf8("\xE6\x97\xA5\xE6\x9C\xAC");  // true（「日本」）
    bool bad = uv::is_valid_utf8("\xE6\x97");                  // false（途中で切れている）

    // 不正な位置を調べる（"a\xFFb" の \xFF は 1 バイト目）
    std::size_t pos = uv::first_error_offset("a\xFF" "b");     // 1
    std::size_t none = uv::first_error_offset("abc");          // std::string_view::npos
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

## 関数

| 関数 | 戻り値 | 説明 |
| --- | --- | --- |
| `is_valid_utf8(std::string_view bytes) noexcept` | `bool` | 正しい UTF-8 なら `true`。空の列も `true` |
| `first_error_offset(std::string_view bytes)` | `std::size_t` | 最初に不正な文字の先頭バイトの位置。正しければ `std::string_view::npos` |

位置はバイト単位です。文字数ではありません。

## 規則

- 1 バイト文字は 0x00〜0x7F です。
- 2 バイト文字は先頭が 0xC2〜0xDF です。0xC0 と 0xC1 は過長表現なので不正です。
- 3 バイト文字は先頭が 0xE0〜0xEF です。
  - 0xE0 の次は 0xA0〜0xBF です（0x80〜0x9F は過長表現）。
  - 0xED の次は 0x80〜0x9F です（0xA0〜0xBF はサロゲート）。
- 4 バイト文字は先頭が 0xF0〜0xF4 です。
  - 0xF0 の次は 0x90〜0xBF です（0x80〜0x8F は過長表現）。
  - 0xF4 の次は 0x80〜0x8F です（0x90 以上は U+10FFFF を超える）。
- 続きのバイトは 0x80〜0xBF です。
- 次は不正です。
  - 過長表現（例: `"\xC0\xAF"`）
  - サロゲート U+D800〜U+DFFF（例: `"\xED\xA0\x80"`）
  - U+10FFFF を超える値（例: `"\xF4\x90\x80\x80"`）
  - 途中で切れた列（例: `"\xE6\x97"`）
  - 単独の 0xFF などの、先頭として使えないバイト
- 空の列は正しい UTF-8 です。

## 制約

- 文字の数え方、表示幅、正規化は行いません。それらは utf8_text の役割です。
- 変換（UTF-8 から別の文字コードへの変換など）は行いません。
- 不正な列を直す処理はありません。位置を返すだけです。

## テスト

```bash
cd Cpp/original/utf8_validate
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_utf8_validate.cpp -o utf8_validate_test
./utf8_validate_test
```

CMake を使う場合は `-DOLJ_UTF8_VALIDATE_BUILD_TESTS=ON`（既定）でテストをビルドし、`ctest` で実行します。
