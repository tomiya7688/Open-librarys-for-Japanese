# char_ngram

C++17 で使える、文字列から文字単位の n-gram（連続する n 文字の並び）を取り出す小さなヘッダライブラリです。

文字は char32_t（コードポイント）単位で数えます。検索の索引や、類似度の計算の前処理に使えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [char_ngram の設計書](../../../docs/libraries/char-ngram.md) を正本とします。

## できること

- n-gram の取り出し: `char_ngram::ngrams(text, n)`
- n-gram の件数: `char_ngram::count(length, n)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/char_ngram.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "char_ngram.hpp"

#include <cstddef>

int main() {
    namespace cn = char_ngram;

    // 「日」「本」「語」
    std::vector<std::u32string> one = cn::ngrams(U"日本語", 1);
    // 「日本」「本語」
    std::vector<std::u32string> two = cn::ngrams(U"日本語", 2);

    // 件数は ngrams の結果と一致する（3 字の 2-gram は 2 件）
    std::size_t c = cn::count(3, 2);
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

## 規則

- 先頭から順に、n 文字ずつの部分文字列を返します。
- 文字列の長さが n より短いときは空のリストを返します。
- 数えるのはコードポイント（char32_t）単位です。
- 結合文字（例: 濁点の結合形 `U+3099`）は、基の文字とは別の 1 文字として数えます。「か」＋結合濁点は 2 文字です。
- 絵文字のように、コードポイントが 1 つの文字は 1 文字として数えます（`U+1F600` は 1 文字）。
- n が 0 の場合は `std::invalid_argument` を投げます。
- 件数（`count`）は `length >= n` のとき `length - n + 1`、それ以外は 0 です。加算ではなく減算で判定するため、大きい値でも溢れません。

## 制約

- 書記素クラスタ（結合文字をまとめた見かけの 1 文字）では数えません。
- 文字コードの変換（UTF-8 など）は行いません。入力は char32_t の列です。

## テスト

```bash
cd Cpp/original/char_ngram
cmake -S . -B build -DOLJ_CHAR_NGRAM_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_char_ngram.cpp -o char_ngram_test
./char_ngram_test
```
