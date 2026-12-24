#pragma once

#include <cstdint>
#include <string_view>

namespace jp_fnv1a {

namespace detail {

// 64 ビット FNV-1a のオフセット基底
inline constexpr std::uint64_t kOffset64 = 0xcbf29ce484222325ULL;
// 64 ビット FNV-1a のプライム
inline constexpr std::uint64_t kPrime64 = 0x100000001b3ULL;
// 32 ビット FNV-1a のオフセット基底
inline constexpr std::uint32_t kOffset32 = 0x811c9dc5U;
// 32 ビット FNV-1a のプライム
inline constexpr std::uint32_t kPrime32 = 0x01000193U;

}  // namespace detail

/*
{
  "責務": { "fnv1a_64": "バイト列の FNV-1a の 64 ビットのハッシュ値を計算する" },
  "処理": [
    "ハッシュ値をオフセット基底で初期化する",
    "入力の各バイトについて、ハッシュ値へ XOR してからプライムを掛ける",
    "ハッシュ値を返す"
  ],
  "引数": {
    "data": "ハッシュ値を計算する元のバイト列。空でもよい"
  },
  "戻り値": { "hash": "64 ビットの FNV-1a のハッシュ値。空の入力ではオフセット基底" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "符号なし 64 ビットの乗算は法 2^64 で定義されるため、オーバーフローは起きない",
    "同じ入力からは必ず同じ値を返す"
  ]
}
*/
inline std::uint64_t fnv1a_64(std::string_view data) {
    // 計算を始める前のハッシュ値はオフセット基底
    std::uint64_t hash = detail::kOffset64;
    for (const char ch : data) {
        // 1 バイトを XOR してからプライムを掛ける（FNV-1a の順序）
        hash ^= static_cast<std::uint64_t>(static_cast<unsigned char>(ch));
        hash *= detail::kPrime64;
    }
    return hash;
}

/*
{
  "責務": { "fnv1a_32": "バイト列の FNV-1a の 32 ビットのハッシュ値を計算する" },
  "処理": [
    "ハッシュ値をオフセット基底で初期化する",
    "入力の各バイトについて、ハッシュ値へ XOR してからプライムを掛ける",
    "ハッシュ値を返す"
  ],
  "引数": {
    "data": "ハッシュ値を計算する元のバイト列。空でもよい"
  },
  "戻り値": { "hash": "32 ビットの FNV-1a のハッシュ値。空の入力ではオフセット基底" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "符号なし 32 ビットの乗算は法 2^32 で定義されるため、オーバーフローは起きない",
    "同じ入力からは必ず同じ値を返す"
  ]
}
*/
inline std::uint32_t fnv1a_32(std::string_view data) {
    // 計算を始める前のハッシュ値はオフセット基底
    std::uint32_t hash = detail::kOffset32;
    for (const char ch : data) {
        // 1 バイトを XOR してからプライムを掛ける（FNV-1a の順序）
        hash ^= static_cast<std::uint32_t>(static_cast<unsigned char>(ch));
        hash *= detail::kPrime32;
    }
    return hash;
}

/*
{
  "責務": { "FNV1a64": "fnv1a_64 の日本語の別名として、同じ値を返す" },
  "処理": ["fnv1a_64 へそのまま委譲する"],
  "引数": {
    "data": "ハッシュ値を計算する元のバイト列"
  },
  "戻り値": { "hash": "fnv1a_64 と同じ 64 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["名前は FNV-1a 64 ビットを日本語で書いたもの"]
}
*/
inline std::uint64_t FNV1a64(std::string_view data) {
    return fnv1a_64(data);
}

/*
{
  "責務": { "FNV1a32": "fnv1a_32 の日本語の別名として、同じ値を返す" },
  "処理": ["fnv1a_32 へそのまま委譲する"],
  "引数": {
    "data": "ハッシュ値を計算する元のバイト列"
  },
  "戻り値": { "hash": "fnv1a_32 と同じ 32 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["名前は FNV-1a 32 ビットを日本語で書いたもの"]
}
*/
inline std::uint32_t FNV1a32(std::string_view data) {
    return fnv1a_32(data);
}

}  // namespace jp_fnv1a
