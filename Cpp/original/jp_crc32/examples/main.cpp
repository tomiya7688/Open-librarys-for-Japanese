#include <cstdint>
#include <cstdio>
#include <string_view>

#include "jp_crc32.hpp"

/*
{
  "責務": { "print_crc": "バイト列の CRC-32 を、標準出力へ 16 進数で表示する" },
  "処理": [
    "jp_crc32::crc32 で値を求める",
    "0x と 8 桁の 16 進数で表示する"
  ],
  "引数": {
    "label": "表示する名前",
    "data": "CRC-32 を求めるバイト列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "名前と CRC-32 の値を表示する" },
  "エラー": {},
  "補足": ["日本語の別名（巡回冗長検査32）でも同じ値が得られる"]
}
*/
void print_crc(std::string_view label, std::string_view data) {
    const std::uint32_t value = jp_crc32::crc32(data);
    std::printf("%.*s: 0x%08X\n", static_cast<int>(label.size()), label.data(), static_cast<unsigned int>(value));
}

int main() {
    // 検査用の標準的な入力の値
    print_crc("123456789", "123456789");

    // 空の入力の値は 0
    print_crc("empty", "");

    // データを分割して更新すると、一括の値と同じになる
    const std::string_view head = "hello, ";
    const std::string_view tail = "world";
    const std::uint32_t partial = jp_crc32::crc32_update(jp_crc32::crc32(head), tail);
    const std::uint32_t whole = jp_crc32::巡回冗長検査32(std::string_view("hello, world"));
    std::printf("split equals whole: %s\n", partial == whole ? "yes" : "no");
    return 0;
}
