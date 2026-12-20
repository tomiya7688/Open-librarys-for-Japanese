#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

#include "char_ngram.hpp"

/*
{
  "責務": { "print_grams": "n-gram の一覧を、コードポイントの 16 進数で標準出力に表示する" },
  "処理": [
    "件数を先頭に表示する",
    "各 n-gram の文字をコードポイントの 16 進数（U+ 形式）で 1 行ずつ表示する"
  ],
  "引数": {
    "grams": "表示する n-gram の一覧"
  },
  "戻り値": [],
  "副作用": { "標準出力": "件数と各 n-gram のコードポイントを表示する" },
  "エラー": {},
  "補足": ["文字列を UTF-8 に変換せず、コードポイントの値で表示する（端末の表示に依存しない）"]
}
*/
void print_grams(const std::vector<std::u32string>& grams) {
    std::printf("件数: %zu\n", grams.size());
    for (const std::u32string& gram : grams) {
        std::printf("  ");
        // 文字ごとにコードポイントを表示する
        for (char32_t ch : gram) {
            std::printf("U+%04X ", static_cast<unsigned int>(ch));
        }
        std::printf("\n");
    }
}

/*
{
  "責務": { "main": "n-gram の取り出しと件数の使用例を標準出力に表示する" },
  "処理": [
    "日本語の 1-gram と 2-gram を表示する",
    "count で求めた件数と ngrams の件数が一致することを表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "n-gram の一覧と件数を表示する" },
  "エラー": {},
  "補足": ["n に 0 を渡すと std::invalid_argument が投げられる"]
}
*/
int main() {
    namespace cn = char_ngram;
    const std::u32string text = U"日本語";

    // 1 文字ずつの n-gram
    std::printf("1-gram:\n");
    print_grams(cn::ngrams(text, 1));

    // 2 文字ずつの n-gram
    std::printf("2-gram:\n");
    print_grams(cn::ngrams(text, 2));

    // count と ngrams の件数の一致を確かめる
    std::printf("count(3, 2) = %zu, ngrams の件数 = %zu\n",
                cn::count(text.size(), 2), cn::ngrams(text, 2).size());
    return 0;
}
