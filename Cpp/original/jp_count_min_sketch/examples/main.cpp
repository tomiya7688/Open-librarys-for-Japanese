#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string_view>

#include "jp_count_min_sketch.hpp"

/*
{
  "責務": { "print_estimate": "文字列と推定の出現回数を、標準出力へ 1 行で表示する" },
  "処理": [
    "count_min_sketch::estimate で推定値を求める",
    "文字列の内容と推定値を 1 行に表示する"
  ],
  "引数": {
    "sketch": "推定に使う表",
    "word": "推定する UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "文字列と推定値を表示する" },
  "エラー": {},
  "補足": ["表示は C 形式の %.*s で出すため、バイト列をそのまま渡す"]
}
*/
void print_estimate(const jp_count_min_sketch::count_min_sketch& sketch, std::string_view word) {
  // 推定の出現回数
  const std::uint64_t n = sketch.estimate(word);
  std::printf("%.*s : %llu\n", static_cast<int>(word.size()), word.data(),
              static_cast<unsigned long long>(n));
}

/*
{
  "責務": { "main": "小さな表に文字列を入れ、推定の出現回数を表示する" },
  "処理": [
    "幅 1024・深さ 4 の表を作る",
    "文字列とその件数を入れる",
    "入れた文字列の推定を表示し、入れていない文字列の推定も表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "0 は正常終了" },
  "副作用": { "標準出力": "推定値を表示する" },
  "エラー": {},
  "補足": ["表の幅と深さは、目安として使う値であり、件数の多さに合わせて決める"]
}
*/
int main() {
  // 幅 1024、深さ 4 の表
  jp_count_min_sketch::count_min_sketch sketch(1024, 4);

  // 文字列とその件数の組
  sketch.add("東京", 3);
  sketch.add("大阪", 2);
  sketch.add("東京", 1);

  print_estimate(sketch, "東京");
  print_estimate(sketch, "大阪");
  print_estimate(sketch, "京都");
  return 0;
}
