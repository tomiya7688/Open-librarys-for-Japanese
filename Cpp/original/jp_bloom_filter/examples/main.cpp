#include <cstddef>
#include <cstdio>
#include <string_view>

#include "jp_bloom_filter.hpp"

/*
{
  "責務": { "print_result": "文字列が含まれる可能性があるかを、標準出力へ 1 行で表示する" },
  "処理": [
    "possibly_contains で判定する",
    "文字列と判定結果を 1 行に表示する"
  ],
  "引数": {
    "filter": "判定に使うフィルタ",
    "text": "調べる UTF-8 文字列"
  },
  "戻り値": {},
  "副作用": { "標準出力": "文字列と判定結果を表示する" },
  "エラー": {},
  "補足": [ "表示は C 形式の %.*s で出すため、バイト列をそのまま渡す" ]
}
*/
void print_result(const jp_bloom_filter::bloom_filter &filter, std::string_view text) {
  // 含まれる可能性があれば true
  const bool maybe = filter.possibly_contains(text);
  std::printf("%.*s : %s\n", static_cast<int>(text.size()), text.data(),
              maybe ? "含まれる可能性あり" : "含まれない");
}

/*
{
  "責務": { "main": "日本語の単語を Bloom フィルタに入れ、判定と偽陽性率の近似値を表示する" },
  "処理": [
    "m = 1024、k = 4 のフィルタを作る",
    "単語を追加する",
    "追加した語と、追加していない語を判定して表示する",
    "件数 3 のときの偽陽性率の近似値を表示する"
  ],
  "引数": {},
  "戻り値": {
    "exit_code": "常に 0"
  },
  "副作用": { "標準出力": "判定結果と近似値を表示する" },
  "エラー": {},
  "補足": [ "実際の判定は偽陽性を含むので、true は確実な一致ではない" ]
}
*/
int main() {
  jp_bloom_filter::bloom_filter filter(1024, 4);
  filter.insert("東京都");
  filter.insert("大阪府");
  filter.insert("こんにちは");

  print_result(filter, "東京都");
  print_result(filter, "こんにちは");
  print_result(filter, "京都府");

  std::printf("偽陽性率の近似（n=3）: %.3e\n",
              filter.expected_false_positive_rate(3));
  return 0;
}
