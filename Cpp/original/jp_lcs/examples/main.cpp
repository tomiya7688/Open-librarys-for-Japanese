#include <cstdio>
#include <stdexcept>
#include <string>

#include "jp_lcs.hpp"

/*
{
  "責務": { "main": "日本語の文字列 2 組で LCS の長さと列を表示する使用例" },
  "処理": [
    "2 組の UTF-8 文字列を用意する",
    "lcs_length で長さを求めて表示する",
    "lcs で列を求めて UTF-8 に戻し、表示する",
    "不正な UTF-8 を例外で扱う例を表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "正常終了なら 0" },
  "副作用": { "標準出力": "長さと列を表示する", "標準エラー": "例外の内容を表示する" },
  "エラー": { "std::invalid_argument": "入力が不正な UTF-8 の場合は表示して 1 を返す" },
  "補足": ["UTF-32 の列を表示するために、簡単な UTF-8 変換をこの例の中に書いている"]
}
*/
int main() {
    try {
        // 比較する 2 つの文字列
        const std::string a = "東京都庁";
        const std::string b = "京都府庁";
        std::printf("長さ: %zu\n", jp_lcs::lcs_length(a, b));
        // 列（UTF-32）を UTF-8 に戻して表示する
        const std::u32string seq = jp_lcs::lcs(a, b);
        std::string out;
        for (const char32_t cp : seq) {
            if (cp < 0x80U) {
                out.push_back(static_cast<char>(cp));
            } else if (cp < 0x800U) {
                out.push_back(static_cast<char>(0xC0U | (cp >> 6U)));
                out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
            } else if (cp < 0x10000U) {
                out.push_back(static_cast<char>(0xE0U | (cp >> 12U)));
                out.push_back(static_cast<char>(0x80U | ((cp >> 6U) & 0x3FU)));
                out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
            } else {
                out.push_back(static_cast<char>(0xF0U | (cp >> 18U)));
                out.push_back(static_cast<char>(0x80U | ((cp >> 12U) & 0x3FU)));
                out.push_back(static_cast<char>(0x80U | ((cp >> 6U) & 0x3FU)));
                out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
            }
        }
        std::printf("列: %s\n", out.c_str());
    } catch (const std::invalid_argument& e) {
        std::fprintf(stderr, "例外: %s\n", e.what());
        return 1;
    }
    // 不正な UTF-8 は std::invalid_argument になるため、例外を捕まえて表示する
    try {
        (void)jp_lcs::lcs_length("\x80", "abc");
    } catch (const std::invalid_argument& e) {
        std::printf("不正な入力の例: %s\n", e.what());
    }
    return 0;
}
