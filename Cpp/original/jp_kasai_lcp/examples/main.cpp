#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <string_view>
#include <vector>

#include "jp_kasai_lcp.hpp"

namespace {

/*
{
  "責務": { "naive_suffix_array": "接尾辞を文字列比較で並べ替え、例示用の接尾辞配列を作る" },
  "処理": [
    "0 から text の大きさ - 1 までの開始位置の配列を作る",
    "各開始位置の接尾辞を std::string_view で比べ、辞書順に並べ替える"
  ],
  "引数": {
    "text": "対象の文字列"
  },
  "戻り値": { "suffix_array": "辞書順に並べた接尾辞の開始位置の配列" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "計算量は O(n^2 log n) 程度なので、小さな入力の例にだけ使う",
    "std::char_traits<char> の比較は符号なしとして行われるため、0xFF を含む入力でも順序が正しい"
  ]
}
*/
std::vector<std::size_t> naive_suffix_array(std::string_view text) {
    // 開始位置 0 から text の大きさ - 1 までを並べた配列
    std::vector<std::size_t> suffix_array(text.size());
    for (std::size_t i = 0; i < suffix_array.size(); ++i) {
        suffix_array[i] = i;
    }
    // 接尾辞の内容で辞書順に並べ替える
    std::sort(suffix_array.begin(), suffix_array.end(), [text](std::size_t a, std::size_t b) {
        return text.substr(a) < text.substr(b);
    });
    return suffix_array;
}

}  // namespace

/*
{
  "責務": { "print_lcp": "文字列の接尾辞配列と LCP 配列を、標準出力へ表示する" },
  "処理": [
    "naive_suffix_array で接尾辞配列を求める",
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
    const std::vector<std::size_t> sa = naive_suffix_array(text);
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
