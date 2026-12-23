#include <cstddef>
#include <cstdio>
#include <string_view>
#include <vector>

#include "jp_kasai_lcp.hpp"
#include "jp_suffix_array.hpp"

/*
{
  "責務": { "print_lcp": "文字列の接尾辞配列と LCP 配列を、標準出力へ表示する" },
  "処理": [
    "jp_suffix_array::build_suffix_array で接尾辞配列を求める",
    "jp_kasai_lcp::kasai_lcp で LCP 配列を求める",
    "位置・LCP・接尾辞を 1 行ずつ表示する"
  ],
  "引数": {
    "text": "対象の UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "接尾辞配列と LCP を表示する" },
  "エラー": {},
  "補足": ["接尾辞は表示のためにバイト列をそのまま出すので、日本語は 3 バイトずつ続けて見える"]
}
*/
void print_lcp(std::string_view text) {
    // 接尾辞の開始位置を辞書順に並べた配列
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(text);
    // 隣り合う接尾辞の最長共通接頭辞の長さ
    const std::vector<std::size_t> lcp = jp_kasai_lcp::kasai_lcp(text, sa);
    std::printf("text: %.*s\n", static_cast<int>(text.size()), text.data());
    for (std::size_t r = 0; r < sa.size(); ++r) {
        const std::string_view suffix = text.substr(sa[r]);
        std::printf("%zu\t%zu\t%.*s\n", sa[r], lcp[r], static_cast<int>(suffix.size()), suffix.data());
    }
}

/*
{
  "責務": { "main": "LCP 計算の例を表示する" },
  "処理": [
    "banana と日本語の例について print_lcp を呼ぶ"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "接尾辞配列と LCP を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
    print_lcp("banana");
    print_lcp("東京都東京");
    return 0;
}
