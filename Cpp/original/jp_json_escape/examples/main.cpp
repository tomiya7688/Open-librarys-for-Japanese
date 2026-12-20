#include <cstdio>
#include <string>

#include "jp_json_escape.hpp"

/*
{
  "責務": { "print_escaped": "文字列をエスケープした結果を、引用符ありとなしで標準出力に表示する" },
  "処理": [
    "escape_json_string で引用符なしの形を求めて表示する",
    "quote_json_string で引用符ありの形を求めて表示する"
  ],
  "引数": {
    "text": "表示する元の文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "エスケープ前後の結果を表示する" },
  "エラー": {},
  "補足": ["表示は JSON の文字列の形をそのまま示すためのもの"]
}
*/
void print_escaped(const std::string& text) {
    namespace jj = jp_json_escape;
    // 引用符なしのエスケープ結果
    std::printf("escape: %s\n", jj::escape_json_string(text).c_str());
    // 引用符ありの結果
    std::printf("quote:  %s\n", jj::quote_json_string(text).c_str());
}

/*
{
  "責務": { "main": "JSON 文字列へのエスケープの使用例を標準出力に表示する" },
  "処理": [
    "日本語を含む文字列を表示する",
    "引用符・円記号・改行・タブを含む文字列を表示する",
    "制御文字 0x01 を含む文字列を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "変換の結果を表示する" },
  "エラー": {},
  "補足": ["不正な UTF-8 は検査せず、そのままのバイトとして残る"]
}
*/
int main() {
    // 日本語はそのまま残る
    print_escaped("こんにちは");
    // 引用符・円記号・改行・タブ
    print_escaped("He said \"hi\"\\\n\tDone");
    // 制御文字 0x01 は \u0001 になる
    print_escaped(std::string(1, '\x01'));
    return 0;
}
