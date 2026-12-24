#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>
#include <vector>

#include "jp_mtf.hpp"

/*
{
  "責務": { "print_encoded": "文字列を move-to-front
符号化し、符号の列と復号結果を標準出力へ表示する" }, "処理": [
    "jp_mtf::mtf_encode で符号の列を求める",
    "符号の列を 1 行に並べて表示する",
    "jp_mtf::mtf_decode で復号し、元の文字列と一致するかを表示する"
  ],
  "引数": {
    "text": "符号化する UTF-8 のバイト列"
  },
  "戻り値": {},
  "副作用": { "標準出力": "符号の列と復号結果を表示する" },
  "エラー": {},
  "補足": ["日本語は 1 文字 3 バイトなので、符号の数も 3 の倍数になる"]
}
*/
void print_encoded(std::string_view text) {
  // 符号化の結果（各バイトのリスト内の位置）
  const std::vector<std::uint8_t> codes = jp_mtf::mtf_encode(text);
  std::printf("text: %.*s\ncodes:", static_cast<int>(text.size()), text.data());
  for (std::uint8_t code : codes) {
    std::printf(" %u", static_cast<unsigned>(code));
  }
  // 復号して元の文字列に戻るかを確かめる
  const std::string decoded = jp_mtf::mtf_decode(codes);
  std::printf("\nround trip: %s\n", decoded == text ? "ok" : "NG");
}

/*
{
  "責務": { "main": "例として、英語と日本語の文字列を符号化して表示する" },
  "処理": [
    "banana を符号化して表示する",
    "日本語の文字列を符号化して表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "符号の列と復号結果を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  print_encoded("banana");
  print_encoded("あいうえお");
  return 0;
}
