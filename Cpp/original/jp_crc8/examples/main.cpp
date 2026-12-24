#include <cstdint>
#include <cstdio>
#include <string_view>

#include "jp_crc8.hpp"

/*
{
  "責務": { "main": "jp_crc8 の使い方を示す例を表示する" },
  "処理": [
    "文字列の CRC-8 を英語名と日本語の別名で求める",
    "求めた値を 16 進数で表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "計算結果を表示する" },
  "エラー": {},
  "補足": ["他のライブラリには依存しない"]
}
*/
int main() {
    // 検査値の文字列
    const std::string_view text = "123456789";
    // 英語名で CRC-8 を求める
    const std::uint8_t crc = jp_crc8::crc8(text);
    // 日本語の別名で同じ値を求める
    const std::uint8_t crc_alias = jp_crc8::巡回冗長検査8(text);
    std::printf("crc8(\"%.*s\") = 0x%02X\n", static_cast<int>(text.size()), text.data(), static_cast<unsigned>(crc));
    std::printf("巡回冗長検査8 = 0x%02X\n", static_cast<unsigned>(crc_alias));
    return 0;
}
