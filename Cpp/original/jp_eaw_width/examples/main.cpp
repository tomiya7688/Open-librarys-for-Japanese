#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_eaw_width.hpp"

/*
{
  "責務": { "print_width": "文字列の表示幅を、曖昧幅の扱いごとに標準出力へ表示する" },
  "処理": [
    "jp_eaw_width::text_width を ambiguous_wide が false と true の両方で呼ぶ",
    "文字列と 2 つの幅を 1 行に表示する"
  ],
  "引数": {
    "text": "幅を調べる UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "文字列と表示幅を表示する" },
  "エラー": {},
  "補足": ["表示幅は全角 2、半角 1、結合文字 0 で数える"]
}
*/
void print_width(std::string_view text) {
    namespace ew = jp_eaw_width;
    // 曖昧幅を半角として数えた幅
    const std::size_t narrow = ew::text_width(text, false);
    // 曖昧幅を全角として数えた幅
    const std::size_t wide = ew::text_width(text, true);
    std::printf("%s  narrow=%zu  ambiguous_wide=%zu\n", std::string(text).c_str(), narrow, wide);
}

int main() {
    namespace ew = jp_eaw_width;

    // 1 つのコードポイントの幅を調べる
    std::printf("char_width(U+0041 'A') = %zu\n", ew::char_width(U'A', false));
    std::printf("char_width(U+3042 'あ') = %zu\n", ew::char_width(U'あ', false));
    std::printf("char_width(U+0301 結合アキュート) = %zu\n", ew::char_width(U'\u0301', false));

    // 文字列の幅を調べる
    print_width("abc");
    print_width("あいうabc");
    print_width("αβγ");
    return 0;
}
