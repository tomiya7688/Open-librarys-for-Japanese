#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_bwt.hpp"

/*
{
  "責務": { "print_bwt": "文字列を Burrows-Wheeler 変換し、変換結果と逆変換の結果を標準出力へ表示する" },
  "処理": [
    "jp_bwt::bwt_forward で変換後の文字列と主インデックスを求める",
    "jp_bwt::bwt_inverse で元の文字列に戻す",
    "元の文字列、変換後の文字列、主インデックス、復元結果を 1 行ずつ表示する"
  ],
  "引数": {
    "text": "変換する UTF-8 の文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "変換結果と復元結果を表示する" },
  "エラー": {},
  "補足": ["表示は 1 行ずつなので、日本語は 3 バイト単位の文字化けに見えることがある（変換はバイト単位）"]
}
*/
void print_bwt(std::string_view text) {
    // 前向き変換の結果（変換後の文字列と主インデックス）
    const jp_bwt::bwt_result forward = jp_bwt::bwt_forward(text);
    // 変換結果から元に戻した文字列
    const std::string restored = jp_bwt::bwt_inverse(forward.last, forward.primary);
    std::printf("text: %.*s\n", static_cast<int>(text.size()), text.data());
    std::printf("last: %s\n", forward.last.c_str());
    std::printf("primary: %zu\n", forward.primary);
    std::printf("restored: %s\n", restored.c_str());
}

int main() {
    print_bwt("banana");
    print_bwt("abracadabra");
    return 0;
}
