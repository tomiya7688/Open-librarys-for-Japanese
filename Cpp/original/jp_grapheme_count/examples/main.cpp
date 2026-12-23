#include <cstddef>
#include <cstdio>
#include <string_view>

#include "jp_grapheme_count.hpp"

/*
{
  "責務": { "print_count": "文字列の書記素クラスタ数を、標準出力へ 1 行で表示する" }, "処理": [ "jp_grapheme_count::grapheme_count でクラスタ数を求める", "文字列の内容と数を 1 行に表示する"
  ],
  "引数": {
    "text": "数える UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "文字列とクラスタ数を表示する" },
  "エラー": {},
  "補足": ["表示は C 形式の %.*s で出すため、バイト列をそのまま渡す"]
}
*/
void print_count(std::string_view text) {
  // 見た目の 1 文字ごとの数
  const std::size_t n = jp_grapheme_count::grapheme_count(text);
  std::printf("%.*s : %zu\n", static_cast<int>(text.size()), text.data(), n);
}

/*
{
  "責務": { "print_boundaries": "文字列のクラスタの開始バイト位置を、標準出力へ 1 行で表示する" }, "処理": [ "jp_grapheme_count::grapheme_boundaries で開始位置の列を求める", "開始位置を、カンマ区切りで 1 行に表示する"
  ],
  "引数": {
    "text": "調べる UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "開始バイト位置の列を表示する" },
  "エラー": {},
  "補足": []
}
*/
void print_boundaries(std::string_view text) {
  const auto starts = jp_grapheme_count::grapheme_boundaries(text);
  std::printf("boundaries:");
  for (std::size_t i = 0; i < starts.size(); ++i) {
    std::printf("%s%zu", i == 0 ? " " : ",", starts[i]);
  }
  std::printf("\n");
}

/*
{
  "責務": { "main": "書記素クラスタ数の使用例を標準出力へ表示する" },
  "処理": [
    "「か」+ 結合点、「e」+ 結合アクセント、ZWJ の家族絵文字、東京都の数を表示する", "「東京都」の開始バイト位置を表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "常に 0" },
  "副作用": { "標準出力": "使用例の結果を表示する" },
  "エラー": {},
  "補足": ["不正な UTF-8 も例外を投げずに数えられる"]
}
*/
int main() {
  print_count("か\u3099");                                   // 1
  print_count("e\u0301");                                    // 1
  print_count("\U0001F468\u200D\U0001F469\u200D\U0001F467"); // 1
  print_count("東京都");                                     // 3
  print_boundaries("東京都");                                // 0,3,6
  print_count("\xFF\xFE"); // 2（不正な 1 バイトずつ）
  return 0;
}
