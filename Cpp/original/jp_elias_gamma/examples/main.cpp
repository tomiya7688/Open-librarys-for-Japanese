#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_elias_gamma.hpp"

/*
{
  "責務": { "print_encoded": "値の列をガンマ符号化し、バイト列を 16 進数で表示する" },
  "処理": [
    "gamma_encode で値の列を符号化する",
    "得られたバイト列を 1 バイトずつ 16 進数で表示する",
    "gamma_decode で元の値の列に戻し、一致を表示する"
  ],
  "引数": {
    "values": "符号化する値の列。各値は 1 以上"
  },
  "戻り値": [],
  "副作用": { "標準出力": "バイト列と復号の結果を表示する" },
  "エラー": {},
  "補足": ["日本語の別名（ガンマ符号化・ガンマ復号）でも同じ結果が得られる"]
}
*/
void print_encoded(const std::vector<std::uint64_t>& values) {
    // 符号化の結果（各バイトは上位ビットから詰めたもの）
    const std::vector<std::uint8_t> bytes = jp_elias_gamma::gamma_encode(values);
    std::printf("bytes:");
    for (std::uint8_t b : bytes) {
        std::printf(" %02X", static_cast<unsigned>(b));
    }
    std::printf("\n");
    // 元に戻せることを確かめる
    const std::vector<std::uint64_t> decoded = jp_elias_gamma::ガンマ復号(bytes, values.size());
    std::printf("decoded matches: %s\n", decoded == values ? "yes" : "no");
}

int main() {
    print_encoded({1, 2, 3, 4});
    print_encoded({100, 1000, 65535});
    return 0;
}
