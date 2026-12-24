/*
{
  "責務": { "main": "jp_huffman の使い方を示す例を表示する" },
  "処理": [
    "文章から符号表を作る",
    "文章を bit 列に符号化し、長さを表示する",
    "bit 列を復号し、元の文章に戻ることを確かめて表示する"
  ],
  "戻り値": { "exit_code": "正常終了なら 0" },
  "副作用": { "標準出力": "符号化の結果と復号結果を表示する" }
}
*/

#include "jp_huffman.hpp"

#include <cstddef>
#include <iostream>
#include <string>
#include <vector>

int main() {
    const std::string text = "日本語の文章を符号化します。日本語の文章です。";

    // 文章の出現頻度から符号表を作る
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build(text);

    // 文章を bit 列に符号化する
    const std::vector<bool> bits = code.encode(text);
    std::cout << "元の文字列のバイト数: " << text.size() << "\n";
    std::cout << "符号化後の bit 数: " << bits.size() << "\n";

    // bit 列を復号して、元の文章に戻ることを確かめる
    const std::string restored = code.decode(bits);
    std::cout << "復号結果: " << restored << "\n";
    std::cout << (restored == text ? "一致しました" : "一致しません") << "\n";

    return restored == text ? 0 : 1;
}
