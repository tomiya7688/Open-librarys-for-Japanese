#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace jp_crc8 {

/*
{
  "責務": { "crc8": "バイト列の CRC-8（多項式 0x07、初期値 0、入力反映なし、出力反映なし、最終 XOR なし）を、ビット単位の計算で求める" },
  "処理": [
    "CRC の値を 0 で初期化する",
    "各バイトを CRC の上位 8 ビットへ XOR する",
    "そのバイトの 8 ビットについて、最上位ビットが 1 なら左シフトして 0x07 を XOR し、0 なら左シフトだけする",
    "全バイトを処理した後の CRC を返す"
  ],
  "引数": {
    "data": "CRC を計算するバイト列。空でもよい"
  },
  "戻り値": { "crc": "バイト列の CRC-8 の値（0 から 255）。空入力では 0" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "テーブルを持たず、ビット単位で計算する",
    "CRC-8/SMBUS（ATM HEC）と同じ規則。検査値 \"123456789\" に対して 0xF4 を返す"
  ]
}
*/
inline std::uint8_t crc8(std::string_view data) {
    // CRC の現在値（初期値 0）
    std::uint8_t crc = 0;
    // 入力の各バイトを順に取り込む
    for (const char ch : data) {
        // 比較しやすいよう符号なしバイトへ変換して CRC の上位へ XOR する
        crc = static_cast<std::uint8_t>(crc ^ static_cast<std::uint8_t>(ch));
        // 1 バイトの 8 ビットを上位から順に処理する
        for (std::size_t bit = 0; bit < 8; ++bit) {
            if ((crc & 0x80U) != 0) {
                // 最上位ビットが 1 なら、多項式 0x07 で割った余りを取る
                crc = static_cast<std::uint8_t>((crc << 1U) ^ 0x07U);
            } else {
                // 最上位ビットが 0 なら、左へ 1 ビットずらすだけ
                crc = static_cast<std::uint8_t>(crc << 1U);
            }
        }
    }
    return crc;
}

/*
{
  "責務": { "巡回冗長検査8": "crc8 の日本語の別名。同じ計算を行う" },
  "処理": [
    "crc8 へそのまま委譲する"
  ],
  "引数": {
    "data": "CRC を計算するバイト列。空でもよい"
  },
  "戻り値": { "crc": "crc8 と同じ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 の識別子。g++ 10 以降で扱える"]
}
*/
inline std::uint8_t 巡回冗長検査8(std::string_view data) {
    // 同名の英語版へ委譲する
    return crc8(data);
}

}  // namespace jp_crc8
