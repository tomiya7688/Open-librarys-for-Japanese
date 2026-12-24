#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_murmur3.hpp"

/*
{
  "責務": { "main": "jp_murmur3 の使い方を示す例を表示する" },
  "処理": [
    "文字列のハッシュを seed 0 で計算して表示する",
    "同じ入力を別の seed でハッシュし、値が変わることを表示する",
    "日本語の別名 MurmurHash3_32 の結果を表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "常に 0" },
  "副作用": { "標準出力": "ハッシュ値を 16 進で表示する" },
  "エラー": {},
  "補足": [ "暗号学的な強度はないので、パスワードの保存などには使わない" ]
}
*/
int main() {
  // 例に使う入力文字列
  const std::string_view word = "hello";

  std::printf("murmur3_32(\"%.*s\", 0)  = 0x%08x\n", static_cast<int>(word.size()), word.data(),
              jp_murmur3::murmur3_32(word, 0));
  std::printf("murmur3_32(\"%.*s\", 42) = 0x%08x\n", static_cast<int>(word.size()), word.data(),
              jp_murmur3::murmur3_32(word, 42));
  std::printf("MurmurHash3_32(\"%.*s\", 0) = 0x%08x\n", static_cast<int>(word.size()), word.data(),
              jp_murmur3::MurmurHash3_32(word, 0));
  std::printf("murmur3_32(\"\", 0) = 0x%08x\n", jp_murmur3::murmur3_32("", 0));
  return 0;
}
