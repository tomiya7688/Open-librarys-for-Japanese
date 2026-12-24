#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace jp_xxhash32 {

namespace detail {

/*
{
  "責務": { "定数": "xxHash32 の公開仕様で定められた 5 つの素数を保持する" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "フィールド": {
    "kPrime1": "P1 = 2654435761。4 レーンの初期化と混合で使う",
    "kPrime2": "P2 = 2246822519。4 レーンの初期化と混合で使う",
    "kPrime3": "P3 = 3266489917。4 バイト単位の混合で使う",
    "kPrime4": "P4 = 668265263。4 バイト単位の混合で使う",
    "kPrime5": "P5 = 374761393。残りのバイトの混合と、短い入力の初期化で使う"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["値はすべて uint32_t の範囲に収まる"]
}
*/
constexpr std::uint32_t kPrime1 = 2654435761U;
constexpr std::uint32_t kPrime2 = 2246822519U;
constexpr std::uint32_t kPrime3 = 3266489917U;
constexpr std::uint32_t kPrime4 = 668265263U;
constexpr std::uint32_t kPrime5 = 374761393U;

/*
{
  "責務": { "rotl32": "32 ビットの値を左へ r ビット回転する" },
  "処理": [
    "x を左へ r ビットずらした値と、右へ 32 - r ビットずらした値を OR で合わせる"
  ],
  "引数": {
    "x": "回転する 32 ビットの値",
    "r": "回転する量（1 から 31 の値だけを使う）"
  },
  "戻り値": { "rotated": "x を左へ r ビット回転した値" },
  "副作用": {},
  "エラー": {},
  "補足": ["r が 0 の場合は使わない。本ライブラリが使う回転量は 1 から 18 まで"]
}
*/
inline std::uint32_t rotl32(std::uint32_t x, unsigned int r) {
    // 左へずらした部分と、あふれて右端へ戻る部分を合わせる
    return (x << r) | (x >> (32U - r));
}

/*
{
  "責務": { "read_le32": "入力の指定位置から 4 バイトを、リトルエンディアンの 32 ビット値として読む" },
  "処理": [
    "位置 pos から 4 バイトを取り出す",
    "先頭のバイトを最下位のバイトとして組み立てる"
  ],
  "引数": {
    "data": "読み取る入力",
    "pos": "読み始める位置（pos + 4 は data.size() 以下であること）"
  },
  "戻り値": { "value": "4 バイトをリトルエンディアンで並べた 32 ビット値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "読み取りは 1 バイトずつ行うため、アライメントやエンディアンの環境に依存しない",
    "範囲の確認は呼び出し側が行う"
  ]
}
*/
inline std::uint32_t read_le32(std::string_view data, std::size_t pos) {
    // 各バイトを符号なしにしてから、所定の桁の位置へ移す
    const auto b0 = static_cast<std::uint32_t>(static_cast<unsigned char>(data[pos]));
    const auto b1 = static_cast<std::uint32_t>(static_cast<unsigned char>(data[pos + 1]));
    const auto b2 = static_cast<std::uint32_t>(static_cast<unsigned char>(data[pos + 2]));
    const auto b3 = static_cast<std::uint32_t>(static_cast<unsigned char>(data[pos + 3]));
    return b0 | (b1 << 8U) | (b2 << 16U) | (b3 << 24U);
}

/*
{
  "責務": { "round_lane": "16 バイトの区画の 1 レーン分を、1 個の 32 ビット値で混合する" },
  "処理": [
    "入力値に P2 を掛けて acc へ加える",
    "13 ビット左へ回転し、P1 を掛ける"
  ],
  "引数": {
    "acc": "レーンの現在の値",
    "input": "区画から読んだ 32 ビットの値"
  },
  "戻り値": { "next": "混合後のレーンの値" },
  "副作用": {},
  "エラー": {},
  "補足": ["乗算と加算はすべて uint32_t の modulo 2^32 で行われる"]
}
*/
inline std::uint32_t round_lane(std::uint32_t acc, std::uint32_t input) {
    // 入力を P2 で混ぜて加え、回転してから P1 を掛ける
    acc += input * kPrime2;
    acc = rotl32(acc, 13U);
    return acc * kPrime1;
}

/*
{
  "責務": { "avalanche": "最後の値を、ビットが全体へ広がるように混ぜ直す" },
  "処理": [
    "右へ 15 ビットずらした値を XOR し、P2 を掛ける",
    "右へ 13 ビットずらした値を XOR し、P3 を掛ける",
    "右へ 16 ビットずらした値を XOR する"
  ],
  "引数": {
    "h": "残りのバイトまで処理した途中の値"
  },
  "戻り値": { "hash": "最終的なハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["公開仕様で定められた最終混合の手順である"]
}
*/
inline std::uint32_t avalanche(std::uint32_t h) {
    // 上位のビットを下位へ混ぜ、乗算で各ビットを広げる
    h ^= h >> 15U;
    h *= kPrime2;
    h ^= h >> 13U;
    h *= kPrime3;
    h ^= h >> 16U;
    return h;
}

}  // namespace detail

/*
{
  "責務": { "xxhash32": "バイト列と seed から xxHash32 の 32 ビットのハッシュ値を計算する" },
  "処理": [
    "入力が 16 バイト以上なら、4 レーンで 16 バイトずつ混合し、4 レーンの和を初期値とする",
    "入力が 16 バイト未満なら、seed と P5 から初期値を作る",
    "入力の長さを加える",
    "残りを 4 バイトずつ、続けて 1 バイトずつ混合する",
    "最後に avalanche で混ぜ直して返す"
  ],
  "引数": {
    "data": "ハッシュするバイト列（空でもよい）",
    "seed": "ハッシュの初期値。同じ入力でも seed が違えば別の値になる"
  },
  "戻り値": { "hash": "32 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "例外は投げない。入力の内容を書き換えない",
    "長さは公開仕様どおり、下位 32 ビットを使う",
    "空入力で seed が 0 のときの値は 0x02CC5D05"
  ]
}
*/
inline std::uint32_t xxhash32(std::string_view data, std::uint32_t seed) {
    const std::size_t len = data.size();
    std::size_t pos = 0;
    std::uint32_t h = 0;

    if (len >= 16) {
        // 4 レーンの初期値を seed から作る
        std::uint32_t v1 = seed + detail::kPrime1 + detail::kPrime2;
        std::uint32_t v2 = seed + detail::kPrime2;
        std::uint32_t v3 = seed;
        std::uint32_t v4 = seed - detail::kPrime1;
        // 16 バイトの区画を、レーンごとに 4 バイトずつ混ぜる
        while (len - pos >= 16) {
            v1 = detail::round_lane(v1, detail::read_le32(data, pos));
            v2 = detail::round_lane(v2, detail::read_le32(data, pos + 4));
            v3 = detail::round_lane(v3, detail::read_le32(data, pos + 8));
            v4 = detail::round_lane(v4, detail::read_le32(data, pos + 12));
            pos += 16;
        }
        // 4 レーンの値を、異なる回転量で 1 つにまとめる
        h = detail::rotl32(v1, 1U) + detail::rotl32(v2, 7U) +
            detail::rotl32(v3, 12U) + detail::rotl32(v4, 18U);
    } else {
        // 16 バイト未満の入力は、seed と P5 から初期値を作る
        h = seed + detail::kPrime5;
    }

    // 入力の長さ（下位 32 ビット）を加える
    h += static_cast<std::uint32_t>(len);

    // 残りの 4 バイトの区画を混ぜる
    while (len - pos >= 4) {
        h += detail::read_le32(data, pos) * detail::kPrime3;
        h = detail::rotl32(h, 17U) * detail::kPrime4;
        pos += 4;
    }

    // 4 バイト未満の残りを 1 バイトずつ混ぜる
    while (pos < len) {
        h += static_cast<std::uint32_t>(static_cast<unsigned char>(data[pos])) * detail::kPrime5;
        h = detail::rotl32(h, 11U) * detail::kPrime1;
        ++pos;
    }

    return detail::avalanche(h);
}

/*
{
  "責務": { "xxハッシュ32": "xxhash32 の日本語の別名。同じ値を返す" },
  "処理": [
    "xxhash32 へそのまま渡す"
  ],
  "引数": {
    "data": "ハッシュするバイト列",
    "seed": "ハッシュの初期値"
  },
  "戻り値": { "hash": "xxhash32 と同じ 32 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 の識別子を使う。C++17 のコンパイラが UTF-8 の識別子を受け付ける必要がある"]
}
*/
inline std::uint32_t xxハッシュ32(std::string_view data, std::uint32_t seed) {
    // 別名は本体の関数へ委譲し、値の計算を 1 か所にまとめる
    return xxhash32(data, seed);
}

}  // namespace jp_xxhash32
