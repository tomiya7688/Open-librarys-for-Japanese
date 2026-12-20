# jp_truncate

C++17 で使える、UTF-8 の文字列を表示幅で切り詰め、末尾に省略記号を付ける小さなヘッダライブラリです。

一覧の表やボタンに収まるように、全角と半角の幅を考えて切り詰めます。文字数（字数）は数えず、表示幅だけを扱います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-truncate の設計書](../../../docs/libraries/jp-truncate.md) を正本とします。

## できること

- 表示幅で切り詰める: `truncate_width(text, max_width, ellipsis)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_truncate.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_truncate.hpp"

#include <string>

int main() {
    namespace jt = jp_truncate;

    std::string a = jt::truncate_width("abcdef", 5, "...");       // "ab..."（幅 5）
    std::string b = jt::truncate_width("あいうえお", 6, "...");   // "あ..."（幅 5）
    std::string c = jt::truncate_width("あい", 4, "...");         // "あい"（収まるのでそのまま）
}
```

## 表示幅の規則

表示幅は、次の簡易表で決めます。表に無い文字は幅 1 です。

| 範囲（コードポイント） | 幅 |
| --- | --- |
| U+1100〜U+115F | 2 |
| U+2E80〜U+A4CF（ただし U+303F を除く） | 2 |
| U+AC00〜U+D7A3 | 2 |
| U+F900〜U+FAFF | 2 |
| U+FE30〜U+FE4F | 2 |
| U+FF00〜U+FF60 | 2 |
| U+FFE0〜U+FFE6 | 2 |
| U+20000〜U+3FFFD | 2 |
| それ以外（ASCII を含む） | 1 |

この表は簡易的なものです。すべての文字の正確な表示幅を保証するものではありません。

## 切り詰めの規則

- 全体の表示幅が `max_width` 以下なら、そのまま返します。空文字は空文字を返します。
- 収まらない時は、本文を切ってから `ellipsis` を末尾に付けます。省略記号も表示幅に含めます。
- 文字の途中では切らず、コードポイントの境目で切ります。
- 省略記号の幅が `max_width` を超える場合は、省略記号を付けずに切ります。
- 不正な UTF-8 は検査しません（検査は `utf8_validate` の役割です）。ただし範囲外を読まず、無限ループはしません。

## 文字数の数え方

文字数（字数）の数え方は `utf8_text` の役割です。このライブラリは表示幅だけを扱い、文字数は数えません。

## テスト

```bash
cd Cpp/original/jp_truncate
cmake -S . -B build -DOLJ_JP_TRUNCATE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_truncate.cpp -o jp_truncate_test
./jp_truncate_test
```

## 制約

- 結合文字・絵文字の連結・合字の幅は扱いません。コードポイント単位で数えます。
- 不正な UTF-8 の検査は行いません。
