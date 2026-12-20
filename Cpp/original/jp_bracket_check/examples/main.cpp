#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_bracket_check.hpp"

/*
{
  "責務": { "print_check": "文字列の括弧の対応を検査し、結果を標準出力に表示する" },
  "処理": [
    "is_balanced で正しいかを求める",
    "正しければ OK と表示する",
    "正しくなければ first_unbalanced_offset の位置を表示する"
  ],
  "引数": {
    "text": "検査する UTF-8 の文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "検査した文字列と結果を表示する" },
  "エラー": {},
  "補足": ["表示する位置は UTF-8 のバイト位置（0 から数える）"]
}
*/
void print_check(std::string_view text) {
    namespace jb = jp_bracket_check;
    // 対応の判定
    if (jb::is_balanced(text)) {
        std::printf("%s: OK\n", std::string(text).c_str());
        return;
    }
    // 最初に対応しない括弧の位置（バイト）
    std::printf("%s: NG（バイト位置 %zu）\n", std::string(text).c_str(),
                jb::first_unbalanced_offset(text));
}

/*
{
  "責務": { "main": "括弧の検査の使用例を標準出力に表示する" },
  "処理": [
    "正しい例と不正な例を print_check で表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "検査の結果を表示する" },
  "エラー": {},
  "補足": ["ASCII の括弧は対象外なので、対応していなくても OK になる"]
}
*/
int main() {
    print_check("（あ）");
    print_check("（あ");
    print_check("「あ『");
    print_check("『あ』");
    print_check("）");
    return 0;
}
