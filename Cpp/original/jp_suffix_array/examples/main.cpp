#include <cstddef>
#include <cstdio>
#include <string_view>
#include <vector>

#include "jp_suffix_array.hpp"

/*
{
  "責務": { "print_suffixes": "文字列の接尾辞配列と LCP を、標準出力へ表示する" },
  "処理": [
    "jp_suffix_array::build_suffix_array で接尾辞配列を求める",
    "jp_suffix_array::build_lcp で隣り合う LCP を求める",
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
void print_suffixes(std::string_view text) {
    // 接尾辞の開始位置を辞書順に並べた配列
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(text);
    // 隣り合う接尾辞の最長共通接頭辞の長さ
    const std::vector<std::size_t> lcp = jp_suffix_array::build_lcp(text, sa);
    std::printf("text: %.*s\n", static_cast<int>(text.size()), text.data());
    for (std::size_t r = 0; r < sa.size(); ++r) {
        const std::string_view suffix = text.substr(sa[r]);
        std::printf("%zu\t%zu\t%.*s\n", sa[r], lcp[r], static_cast<int>(suffix.size()), suffix.data());
    }
}

/*
{
  "責務": { "print_contains": "部分文字列の有無を判定し、結果を標準出力へ 1 行で表示する" },
  "処理": [
    "接尾辞配列を求めてから jp_suffix_array::contains で判定する",
    "文字列とパターンと判定結果を 1 行に表示する"
  ],
  "引数": {
    "text": "検索対象の UTF-8 文字列",
    "pattern": "探す部分文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "判定結果を 1 行で表示する" },
  "エラー": {},
  "補足": ["検索のたびに接尾辞配列を作るため、同じ文字列を何度も調べる場合は配列を使い回す"]
}
*/
void print_contains(std::string_view text, std::string_view pattern) {
    // 検索に使う接尾辞配列
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(text);
    const bool found = jp_suffix_array::contains(text, sa, pattern);
    std::printf("%.*s contains %.*s : %s\n",
                static_cast<int>(text.size()), text.data(),
                static_cast<int>(pattern.size()), pattern.data(),
                found ? "yes" : "no");
}

int main() {
    print_suffixes("banana");
    print_suffixes("東京都東京");
    print_contains("東京都東京", "東京");
    print_contains("東京都東京", "大阪");
    return 0;
}
