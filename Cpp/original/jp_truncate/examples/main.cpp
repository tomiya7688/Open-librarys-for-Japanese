#include <cstddef>
#include <cstdio>
#include <string>

#include "jp_truncate.hpp"

/*
{
  "責務": { "print_truncated": "文字列を表示幅で切り詰めた結果を標準出力に表示する" },
  "処理": [
    "jp_truncate::truncate_width で切り詰める",
    "元の文字列と切り詰めた結果を 1 行ずつ表示する"
  ],
  "引数": {
    "text": "切り詰める UTF-8 文字列",
    "max_width": "表示幅の上限",
    "ellipsis": "省略記号"
  },
  "戻り値": [],
  "副作用": { "標準出力": "切り詰めた結果を表示する" },
  "エラー": {},
  "補足": ["表示幅は全角 2、半角 1 で数える"]
}
*/
void print_truncated(const std::string& text, std::size_t max_width, const std::string& ellipsis) {
    namespace jt = jp_truncate;
    // 切り詰めた結果を表示する
    const std::string result = jt::truncate_width(text, max_width, ellipsis);
    std::printf("%s (max %zu) -> %s\n", text.c_str(), max_width, result.c_str());
}

/*
{
  "責務": { "main": "切り詰めの使用例を標準出力に表示する" },
  "処理": [
    "半角、全角、混在の文字列を切り詰めて表示する",
    "省略記号の幅が大きい場合の例を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "切り詰めの結果を表示する" },
  "エラー": {},
  "補足": ["省略記号 ... は半角 3 幅として数える"]
}
*/
int main() {
    // 半角の文字列を 5 幅で切る
    print_truncated("abcdef", 5, "...");
    // 全角の文字列を 6 幅で切る（全角 1 字は幅 2）
    print_truncated("あいうえお", 6, "...");
    // 収まる文字列はそのまま
    print_truncated("あい", 4, "...");
    // 省略記号の幅が大きい場合は省略記号を付けない
    print_truncated("abcdef", 2, "...");
    return 0;
}
