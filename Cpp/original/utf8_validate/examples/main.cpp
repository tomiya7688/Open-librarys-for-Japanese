#include <cstdio>
#include <string_view>

#include "utf8_validate.hpp"

/*
{
  "責務": { "print_check": "バイト列の検査結果を標準出力に表示する" },
  "処理": [
    "is_valid_utf8 で正しいかを判定する",
    "不正なら first_error_offset の位置も合わせて表示する"
  ],
  "引数": {
    "label": "表示する列の名前",
    "bytes": "検査するバイト列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "検査結果を 1 行表示する" },
  "エラー": {},
  "補足": ["位置はバイト単位で示す"]
}
*/
void print_check(const char* label, std::string_view bytes) {
    namespace uv = utf8_validate;
    if (uv::is_valid_utf8(bytes)) {
        std::printf("%s: 正しい UTF-8\n", label);
        return;
    }
    std::printf("%s: 不正（位置 %zu バイト目）\n", label, uv::first_error_offset(bytes));
}

/*
{
  "責務": { "main": "UTF-8 検査の使用例を標準出力に表示する" },
  "処理": [
    "正しい列と不正な列を print_check で表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "検査結果を表示する" },
  "エラー": {},
  "補足": ["不正な列の位置は first_error_offset で得られる"]
}
*/
int main() {
    print_check("日本", "\xE6\x97\xA5\xE6\x9C\xAC");
    print_check("絵文字（U+1F600）", "\xF0\x9F\x98\x80");
    print_check("途中で切れた列", "\xE6\x97");
    print_check("a と不正な 0xFF と b", "a\xFF" "b");
    return 0;
}
