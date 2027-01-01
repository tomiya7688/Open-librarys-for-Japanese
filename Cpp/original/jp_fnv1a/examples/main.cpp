#include <cstdint>
#include <cstdio>
#include <string_view>

#include "jp_fnv1a.hpp"

/*
{
  "責務": { "print_hash": "文字列のバイト列について、FNV-1a の 32 ビットと 64 ビットの値を標準出力へ表示する" },
  "処理": [
    "英語の関数名で 32 ビットと 64 ビットの値を求める",
    "日本語の別名で同じ入力の値を求める",
    "16 進数の形式で表示する"
  ],
  "引数": {
    "text": "ハッシュ値を計算する文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "入力と各ハッシュ値を表示する" },
  "エラー": {},
  "補足": ["日本語の別名でも同じ結果が得られる"]
}
*/
void print_hash(std::string_view text) {
    // 英語の関数名で求めた 32 ビットの値
    const std::uint32_t h32 = jp_fnv1a::fnv1a_32(text);
    // 英語の関数名で求めた 64 ビットの値
    const std::uint64_t h64 = jp_fnv1a::fnv1a_64(text);
    std::printf("input: \"%.*s\"\n", static_cast<int>(text.size()), text.data());
    std::printf("  fnv1a_32 = 0x%08x\n", static_cast<unsigned int>(h32));
    std::printf("  fnv1a_64 = 0x%016llx\n", static_cast<unsigned long long>(h64));
    // 日本語の別名は同じ値を返す
    std::printf("  FNV1a32 = 0x%08x, FNV1a64 = 0x%016llx\n",
                static_cast<unsigned int>(jp_fnv1a::FNV1a32(text)),
                static_cast<unsigned long long>(jp_fnv1a::FNV1a64(text)));
}

int main() {
    print_hash("");
    print_hash("a");
    print_hash("foobar");
    return 0;
}
