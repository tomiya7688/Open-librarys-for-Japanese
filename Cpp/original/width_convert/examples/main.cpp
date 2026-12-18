#include <cstdio>
#include <string>

#include "width_convert.hpp"

/*
{
  "責務": { "print_codepoints": "文字列の各文字のコードポイントを、見出しと一緒に表示する" },
  "処理": ["コードポイントの並びを16進数で表示する"],
  "引数": { "label": "表示の見出し", "s": "表示する文字列" },
  "戻り値": [],
  "副作用": { "標準出力": "見出しと、各文字のコードポイントを表示する" }
}
*/
void print_codepoints(const char* label, const std::u32string& s) {
    std::printf("%s:", label);
    for (const char32_t cp : s) {
        std::printf(" U+%04X", static_cast<unsigned int>(cp));
    }
    std::printf("\n");
}

/*
{
  "責務": { "main": "全角と半角の変換の使用例を標準出力に表示する" },
  "処理": [
    "1文字の変換（to_fullwidth・to_halfwidth）を表示する",
    "文字列全体の変換を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "変換の結果を表示する" }
}
*/
int main() {
    namespace wc = width_convert;

    // 1文字の変換: 半角 A を全角にする
    const char32_t full_a = wc::to_fullwidth(U'A');
    std::printf("to_fullwidth(U+0041) = U+%04X\n", static_cast<unsigned int>(full_a));

    // 1文字の変換: 全角空白を半角にする
    const char32_t half_space = wc::to_halfwidth(U'\u3000');
    std::printf("to_halfwidth(U+3000) = U+%04X\n", static_cast<unsigned int>(half_space));

    // 文字列全体の変換
    const std::u32string text = U"Hello, World! 123 ア";
    print_codepoints("元の文字列", text);
    print_codepoints("全角にした結果", wc::to_fullwidth(text));
    print_codepoints("半角にした結果", wc::to_halfwidth(wc::to_fullwidth(text)));
    return 0;
}
