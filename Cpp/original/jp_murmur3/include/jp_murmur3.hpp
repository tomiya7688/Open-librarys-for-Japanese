#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace jp_murmur3 {

namespace detail {

// 4 バイトのブロックを混ぜるときの定数 c1（x86_32 の公開仕様）
inline constexpr std::uint32_t kC1 = 0xcc9e2d51u;
// 4 バイトのブロックを混ぜるときの定数 c2（x86_32 の公開仕様）
inline constexpr std::uint32_t kC2 = 0x1b873593u;
// ブロックを状態へ混ぜるときの加算定数（x86_32 の公開仕様）
inline constexpr std::uint32_t kMixAdd = 0xe6546b64u;

/*
{
  "責務": { "rotl32": "32 ビット値を左へ指定ビット数だけ循環シフトする" },
  "処理": [
    "左シフトした値と、右へ（32 - r）ビットシフトした値を OR する"
  ],
  "引数": {
    "x": "循環シフトする 32 ビット値",
    "r": "シフトするビット数（1 から 31 の値）"
  },
  "戻り値": { "value": "循環シフトした結果" },
  "副作用": {},
  "エラー": {},
  "補足": [ "r は 0 を渡さない（右シフト量が 32 になるため）" ]
}
*/
inline std::uint32_t rotl32(std::uint32_t x, int r) noexcept {
  // 循環シフトの結果
  return (x << r) | (x >> (32 - r));
}

/*
{
  "責務": { "read_u32_le": "バイト列の 4 バイトをリトルエンディアンの 32 ビット値として読む" },
  "処理": [
    "先頭から 4 バイトを 1 バイトずつ読む",
    "下位バイトから順に並べて 32 ビット値を作る"
  ],
  "引数": {
    "p": "読み出す 4 バイトの先頭へのポインタ（4 バイト以上の領域があること）"
  },
  "戻り値": { "value": "リトルエンディアンで解釈した 32 ビット値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "1 バイトずつ組み立てるので、アドレスの整列に依らず、実行環境のエンディアンにも依らない",
    "memcpy と同じく、整列していない領域からの読み出しを安全に行う"
  ]
}
*/
inline std::uint32_t read_u32_le(const unsigned char *p) noexcept {
  // 組み立て中の 32 ビット値
  std::uint32_t v = 0;
  v |= static_cast<std::uint32_t>(p[0]);
  v |= static_cast<std::uint32_t>(p[1]) << 8;
  v |= static_cast<std::uint32_t>(p[2]) << 16;
  v |= static_cast<std::uint32_t>(p[3]) << 24;
  return v;
}

/*
{
  "責務": { "fmix32": "32 ビット値の上位と下位のビットを十分に混ぜる最終混合を行う" },
  "処理": [
    "右シフトと XOR、定数の乗算を交互に行い、ビットを拡散させる"
  ],
  "引数": {
    "h": "混合する 32 ビット値"
  },
  "戻り値": { "value": "最終混合後の 32 ビット値" },
  "副作用": {},
  "エラー": {},
  "補足": [ "x86_32 の公開仕様の最終混合（fmix32）と同じ式" ]
}
*/
inline std::uint32_t fmix32(std::uint32_t h) noexcept {
  // 混合中の値（引数のコピーを書き換える）
  h ^= h >> 16;
  h *= 0x85ebca6bu;
  h ^= h >> 13;
  h *= 0xc2b2ae35u;
  h ^= h >> 16;
  return h;
}

/*
{
  "責務": { "mix_block": "4 バイトのブロックを 1 つ、ハッシュの状態へ混ぜる" },
  "処理": [
    "ブロックに c1 を掛け、15 ビット循環シフトし、c2 を掛ける",
    "状態へ XOR し、13 ビット循環シフトし、加算定数を加えた値で置き換える"
  ],
  "引数": {
    "h": "ハッシュの状態（参照渡しで更新する）",
    "k": "混ぜる 4 バイトのブロックの値"
  },
  "戻り値": {},
  "副作用": { "h": "引数 h を混合後の値に書き換える" },
  "エラー": {},
  "補足": []
}
*/
inline void mix_block(std::uint32_t &h, std::uint32_t k) noexcept {
  // ブロックの混合中の値
  k *= kC1;
  k = rotl32(k, 15);
  k *= kC2;
  h ^= k;
  h = rotl32(h, 13);
  h = h * 5u + kMixAdd;
}

}  // namespace detail

/*
{
  "責務": { "murmur3_32": "バイト列の 32 ビット MurmurHash3（x86_32）を計算する" },
  "処理": [
    "4 バイトずつのブロックを読み、状態へ混ぜる",
    "残りの 1 から 3 バイトを末尾として、c1・c2 の混合をして状態へ XOR する",
    "長さを XOR し、最終混合 fmix32 を通した値を返す"
  ],
  "引数": {
    "data": "ハッシュするバイト列（空でもよい）",
    "seed": "ハッシュの初期値（種）。同じ入力でも種が違えば値が変わる"
  },
  "戻り値": { "hash": "32 ビットのハッシュ値" },
  "副作用": {},
  "エラー": { "例外": "投げない" },
  "補足": [
    "非暗号学的なハッシュであり、暗号学的な強度は持たない",
    "長さは 32 ビットに切り詰めて混ぜる（x86_32 の公開仕様の int 長と同じ扱い）",
    "空入力のときの値は種だけで決まる（seed 0 なら 0）"
  ]
}
*/
inline std::uint32_t murmur3_32(std::string_view data, std::uint32_t seed) noexcept {
  // ハッシュの状態（初期値は種）
  std::uint32_t h = seed;
  // バイト列の先頭へのポインタ（空のときは使わない）
  const auto *bytes = reinterpret_cast<const unsigned char *>(data.data());
  // バイト列の長さ
  const std::size_t len = data.size();
  // 4 バイトのブロックの個数
  const std::size_t blocks = len / 4;

  // 4 バイトずつのブロックを状態へ混ぜる
  for (std::size_t i = 0; i < blocks; ++i) {
    detail::mix_block(h, detail::read_u32_le(bytes + i * 4));
  }

  // 末尾の 1 から 3 バイトを、リトルエンディアンの 1 つの値にまとめる
  const unsigned char *tail = bytes + blocks * 4;
  // 末尾の値（残りが無いときは 0 のまま）
  std::uint32_t k1 = 0;
  switch (len & 3u) {
    case 3:
      k1 ^= static_cast<std::uint32_t>(tail[2]) << 16;
      [[fallthrough]];
    case 2:
      k1 ^= static_cast<std::uint32_t>(tail[1]) << 8;
      [[fallthrough]];
    case 1:
      k1 ^= static_cast<std::uint32_t>(tail[0]);
      k1 *= detail::kC1;
      k1 = detail::rotl32(k1, 15);
      k1 *= detail::kC2;
      h ^= k1;
      break;
    default:
      break;
  }

  // 長さを混ぜ、最終混合を行う
  h ^= static_cast<std::uint32_t>(len);
  return detail::fmix32(h);
}

/*
{
  "責務": { "MurmurHash3_32": "murmur3_32 の日本語の別名として、同じ計算を行う" },
  "処理": [ "murmur3_32 へ引数をそのまま渡し、戻り値を返す" ],
  "引数": {
    "data": "ハッシュするバイト列（空でもよい）",
    "seed": "ハッシュの初期値（種）"
  },
  "戻り値": { "hash": "32 ビットのハッシュ値（murmur3_32 と同じ）" },
  "副作用": {},
  "エラー": { "例外": "投げない" },
  "補足": [ "名前だけが違う同じ関数で、結果は必ず一致する" ]
}
*/
inline std::uint32_t MurmurHash3_32(std::string_view data, std::uint32_t seed) noexcept {
  return murmur3_32(data, seed);
}

}  // namespace jp_murmur3
