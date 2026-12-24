#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_bitpack.hpp"

/*
{
  "責務": { "print_bytes": "バイト列を 16 進数で 1 行に表示する" },
  "処理": [
    "先頭から順に、各バイトを 2 桁の 16 進数で表示する"
  ],
  "引数": {
    "bytes": "表示するバイト列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "16 進数のバイト列を表示する" },
  "エラー": {},
  "補足": []
}
*/
void print_bytes(const std::vector<std::uint8_t>& bytes) {
    for (const std::uint8_t b : bytes) {
        std::printf("%02X ", static_cast<unsigned>(b));
    }
    std::printf("\n");
}

/*
{
  "責務": { "main": "ビット詰めとビット展開の使い方を例として表示する" },
  "処理": [
    "幅 4 で 1, 2 を詰め、結果のバイト列を表示する",
    "同じバイト列を幅 4 で 2 個展開し、値を表示する",
    "日本語の別名（ビット詰め・ビット展開）でも同じ結果になることを表示する"
  ],
  "引数": {},
  "戻り値": { "status": "正常終了なら 0" },
  "副作用": { "標準出力": "詰めた結果と展開した値を表示する" },
  "エラー": {},
  "補足": ["範囲外の値や bytes の不足は例外になる（ここでは例示しない）"]
}
*/
int main() {
    const std::vector<std::uint64_t> values = {1, 2};
    const std::size_t width = 4;

    // 英語の名前で詰める（幅 4 の 1, 2 は 0x12 になる）
    const std::vector<std::uint8_t> bytes = jp_bitpack::bitpack_encode(values, width);
    std::printf("encoded: ");
    print_bytes(bytes);

    // 英語の名前で展開する
    const std::vector<std::uint64_t> decoded = jp_bitpack::bitpack_decode(bytes, width, values.size());
    for (std::size_t i = 0; i < decoded.size(); ++i) {
        std::printf("decoded[%zu] = %llu\n", i, static_cast<unsigned long long>(decoded[i]));
    }

    // 日本語の別名でも同じ結果になる
    const std::vector<std::uint8_t> packed = jp_bitpack::ビット詰め(values, width);
    const std::vector<std::uint64_t> expanded = jp_bitpack::ビット展開(packed, width, values.size());
    std::printf("same result: %s\n", (packed == bytes && expanded == decoded) ? "yes" : "no");
    return 0;
}
