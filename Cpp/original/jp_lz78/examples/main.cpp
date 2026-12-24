#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>
#include <vector>

#include "jp_lz78.hpp"

/*
{
  "責務": { "print_encoding": "文字列の LZ78 符号と復号結果を、標準出力へ表示する" },
  "処理": [
    "jp_lz78::lz78_encode で (辞書番号, 文字) の列を求める",
    "符号を 1 行ずつ表示する",
    "jp_lz78::lz78_decode で復元し、元の文字列の接頭辞になっているかを表示する"
  ],
  "引数": {
    "text": "対象の UTF-8 文字列"
  },
  "戻り値": {},
  "副作用": { "標準出力": "符号と復号結果を表示する" },
  "エラー": {},
  "補足": ["末尾の語句に続く文字がない場合は符号が出ないため、復号結果は元の文字列より短いことがある"]
}
*/
void print_encoding(std::string_view text) {
    // (辞書番号, 文字) の列
    const std::vector<jp_lz78::Code> codes = jp_lz78::lz78_encode(text);
    std::printf("text: %.*s\n", static_cast<int>(text.size()), text.data());
    for (std::size_t i = 0; i < codes.size(); ++i) {
        std::printf("%zu\t(%zu, %d)\n", i, codes[i].first, static_cast<int>(codes[i].second));
    }
    // 符号から戻した文字列
    const std::string back = jp_lz78::lz78_decode(codes);
    std::printf("decoded: %.*s\n", static_cast<int>(back.size()), back.data());
}

int main() {
    print_encoding("abababab");
    print_encoding("\xE3\x81\x82\xE3\x81\x84\xE3\x81\x86");
    return 0;
}
