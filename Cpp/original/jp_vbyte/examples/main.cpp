#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_vbyte.hpp"

/*
{
  "責務": { "print_encoded": "値の列を符号化し、バイトの並びを 16 進数で表示する" },
  "処理": [
    "jp_vbyte::vbyte_encode で値の列を符号化する",
    "得られたバイトを 1 つずつ 16 進数で表示する",
    "表示の後に、復号した値も 1 行ずつ表示する"
  ],
  "引数": {
    "values": "符号化する 64 ビットの符号なし整数の列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "符号化したバイトと、復号した値を表示する" },
  "エラー": {},
  "補足": ["日本語の別名（可変長符号化・可変長復号）でも同じ結果が得られる"]
}
*/
void print_encoded(const std::vector<std::uint64_t>& values) {
    // 符号化したバイトの列（小さい値ほど少ないバイトで表される）
    const std::vector<std::uint8_t> bytes = jp_vbyte::可変長符号化(values);
    std::printf("bytes:");
    for (const std::uint8_t b : bytes) {
        std::printf(" %02X", static_cast<unsigned>(b));
    }
    std::printf("\n");
    // 復号して元の値に戻ることを確かめる
    const std::vector<std::uint64_t> decoded = jp_vbyte::vbyte_decode(bytes);
    for (const std::uint64_t v : decoded) {
        std::printf("decoded: %llu\n", static_cast<unsigned long long>(v));
    }
}

int main() {
    print_encoded({0U, 127U, 128U, 300U});
    return 0;
}
