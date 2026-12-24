#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

namespace jp_crc32 {

namespace detail {

// 反射多項式（IEEE 802.3 の CRC-32 の多項式を bit 反転した値）
inline constexpr std::uint32_t kReflectedPolynomial = 0xEDB88320U;

/*
{
  "責務": { "build_table": "CRC-32 の 256 要素の表を計算して返す" },
  "処理": [
    "各バイト値 n を初期値として、8 回の右シフトと条件付き XOR を行う",
    "結果を表の n 番目へ入れる"
  ],
  "引数": {},
  "戻り値": { "table": "256 要素の CRC-32 の表" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "crc32_update の初回呼び出し時に 1 度だけ実行される",
    "関数内の static 変数の初期化は C++11 以降スレッドセーフ"
  ]
}
*/
inline std::array<std::uint32_t, 256> build_table() {
    std::array<std::uint32_t, 256> table{};
    for (std::uint32_t n = 0; n < 256U; ++n) {
        // 現在の値（バイト値 n から始める）
        std::uint32_t c = n;
        for (int k = 0; k < 8; ++k) {
            // 最下位ビットが 1 なら、反射多項式で割る
            if ((c & 1U) != 0U) {
                c = kReflectedPolynomial ^ (c >> 1U);
            } else {
                c >>= 1U;
            }
        }
        table[n] = c;
    }
    return table;
}

/*
{
  "責務": { "table": "CRC-32 の表を 1 度だけ作り、以後は同じ表を返す" },
  "処理": [
    "関数内の static 変数へ build_table の結果を初回だけ入れる",
    "保持している表への参照を返す"
  ],
  "引数": {},
  "戻り値": { "table": "256 要素の CRC-32 の表への参照" },
  "副作用": { "静的変数": "初回呼び出し時に表を計算して保持する" },
  "エラー": {},
  "補足": ["表は読むだけで変更しない"]
}
*/
inline const std::array<std::uint32_t, 256>& table() {
    // 初回だけ計算され、以後は保持された表を使う
    static const std::array<std::uint32_t, 256> kTable = build_table();
    return kTable;
}

}  // namespace detail

/*
{
  "責務": { "crc32_update": "途中の CRC-32 の値に続きのバイト列を加えて、更新後の値を返す" },
  "処理": [
    "内部の値は最終 XOR 前の形（crc の反転）で扱う",
    "各バイトについて、下位 8 ビットと内部値の XOR で表を引き、内部値を 8 ビット右へ進めて XOR する",
    "最後に内部値を反転して返す"
  ],
  "引数": {
    "crc": "これまでのデータの CRC-32 の値（空なら 0）",
    "data": "続けて加えるバイト列"
  },
  "戻り値": { "crc": "crc に data を加えた後の CRC-32 の値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "crc32_update(crc32(a), b) は crc32(a + b) と同じ値になる",
    "例外は投げない"
  ]
}
*/
inline std::uint32_t crc32_update(std::uint32_t crc, std::string_view data) {
    // 最終 XOR 前の内部値（初期値 0xFFFFFFFF を反転して作る）
    std::uint32_t c = ~crc;
    const auto& tbl = detail::table();
    for (const char ch : data) {
        // 1 バイトを 8 ビットとして扱うため、符号拡張を避けて下位 8 ビットだけ取る
        const auto byte = static_cast<std::uint8_t>(ch);
        c = tbl[(c ^ byte) & 0xFFU] ^ (c >> 8U);
    }
    // 最終 XOR 0xFFFFFFFF
    return ~c;
}

/*
{
  "責務": { "crc32": "バイト列の CRC-32（IEEE 802.3）の値を返す" },
  "処理": [
    "初期値 0 から crc32_update へ、データ全体を渡す"
  ],
  "引数": {
    "data": "CRC-32 を求めるバイト列"
  },
  "戻り値": { "crc": "data の CRC-32 の値（空の入力なら 0）" },
  "副作用": {},
  "エラー": {},
  "補足": ["検査値として 0xCBF43926 が \"123456789\" の値になる"]
}
*/
inline std::uint32_t crc32(std::string_view data) {
    // 空の値 0 から始めると、内部では初期値 0xFFFFFFFF になる
    return crc32_update(0U, data);
}

/*
{
  "責務": { "巡回冗長検査32": "crc32 の日本語の別名" },
  "処理": [
    "crc32 へそのまま渡す"
  ],
  "引数": {
    "data": "CRC-32 を求めるバイト列"
  },
  "戻り値": { "crc": "data の CRC-32 の値" },
  "副作用": {},
  "エラー": {},
  "補足": ["crc32 と同じ結果を返す"]
}
*/
inline std::uint32_t 巡回冗長検査32(std::string_view data) {
    return crc32(data);
}

/*
{
  "責務": { "巡回冗長検査32更新": "crc32_update の日本語の別名" },
  "処理": [
    "crc32_update へそのまま渡す"
  ],
  "引数": {
    "crc": "これまでのデータの CRC-32 の値",
    "data": "続けて加えるバイト列"
  },
  "戻り値": { "crc": "更新後の CRC-32 の値" },
  "副作用": {},
  "エラー": {},
  "補足": ["crc32_update と同じ結果を返す"]
}
*/
inline std::uint32_t 巡回冗長検査32更新(std::uint32_t crc, std::string_view data) {
    return crc32_update(crc, data);
}

}  // namespace jp_crc32
