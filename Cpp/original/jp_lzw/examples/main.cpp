#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_lzw.hpp"

/*
{
  "責務": { "print_roundtrip": "文字列を符号化し、符号の列と復号の結果を標準出力へ表示する" },
  "処理": [
    "lzw_encode で符号の列を作り、符号の数と中身を表示する",
    "lzw_decode で元の文字列に戻し、一致したかを表示する"
  ],
  "引数": {
    "text": "符号化する文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "符号の列と、往復の結果を表示する" },
  "例外": {
    "std::invalid_argument": "復号に失敗した場合（符号化の結果では通常は起きない）"
  },
  "補足": ["日本語の別名（LZW符号化・LZW復号）でも同じ結果になる"]
}
*/
void print_roundtrip(std::string_view text) {
    const std::vector<std::uint16_t> codes = jp_lzw::LZW符号化(text);

    std::printf("input: %.*s (%zu bytes)\n", static_cast<int>(text.size()), text.data(), text.size());
    std::printf("codes: %zu\n", codes.size());
    for (const std::uint16_t code : codes) {
        std::printf("%u ", static_cast<unsigned>(code));
    }
    std::printf("\n");

    const std::string restored = jp_lzw::LZW復号(codes);
    std::printf("restored: %s\n", restored == text ? "same" : "different");
}

/*
{
  "責務": { "main": "LZW 符号化と復号の使い方を例として表示する" },
  "処理": [
    "既知の文字列と、繰り返しの多い文字列で print_roundtrip を呼ぶ",
    "不正な符号を復号して、例外が投げられることを表示する"
  ],
  "引数": {},
  "戻り値": { "status": "正常に終わったら 0" },
  "副作用": { "標準出力": "例の結果を表示する" },
  "例外": {},
  "補足": []
}
*/
int main() {
    print_roundtrip("TOBEORNOTTOBEORTOBEORNOT");
    print_roundtrip("aaaaaaaaaa");

    try {
        // 初期辞書に無い符号 300 を含むので例外になる
        const std::vector<std::uint16_t> broken = {65, 300};
        (void)jp_lzw::lzw_decode(broken);
    } catch (const std::invalid_argument& e) {
        std::printf("error: %s\n", e.what());
    }
    return 0;
}
