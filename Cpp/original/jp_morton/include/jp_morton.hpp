#ifndef OLJ_JP_MORTON_HPP
#define OLJ_JP_MORTON_HPP

#include <cstdint>
#include <utility>

/*
{
  "責務": { "jp_morton": "二次元の座標を Z 順（Morton 符号）の一つの 64 ビット整数に変換する" },
  "処理": [
    "x のビットを偶数位置、y のビットを奇数位置に交互配置する",
    "テーブル法（シフトとマスクの固定回数）でビットを分散・集約する",
    "例外を投げず、全域で符号化と復号が往復一致する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "出典は Morton（1966）の Z 順の定義（ビットの交互配置）",
    "式とアルゴリズムは公開された記述から自前で書いた",
    "他のライブラリの include に依存しない"
  ]
}
*/

namespace jp_morton_detail {

/*
{
  "責務": { "spread32": "32 ビットの値の各ビットを 1 ビットおきの位置に広げる" },
  "処理": [
    "上位側から順に、16・8・4・2・1 ビットずつ左へずらしてマスクを重ねる",
    "ループを使わず、固定回数のシフトとマスクだけで行う"
  ],
  "引数": {
    "v": "広げる 32 ビットの値"
  },
  "戻り値": {
    "広げた結果": "下位 32 ビットの各ビットが偶数位置に並んだ 64 ビットの値"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["morton_encode2 の内部でだけ使う"]
}
*/
inline std::uint64_t spread32(std::uint32_t v) {
    // 64 ビットに広げてから、段ごとにマスクで分散する
    std::uint64_t x = v;
    x = (x | (x << 16)) & 0x0000FFFF0000FFFFULL;
    x = (x | (x << 8)) & 0x00FF00FF00FF00FFULL;
    x = (x | (x << 4)) & 0x0F0F0F0F0F0F0F0FULL;
    x = (x | (x << 2)) & 0x3333333333333333ULL;
    x = (x | (x << 1)) & 0x5555555555555555ULL;
    return x;
}

/*
{
  "責務": { "compact32": "偶数位置に並んだ 64 ビットの値のビットを集めて 32 ビットに戻す" },
  "処理": [
    "偶数位置のビットだけを残す",
    "下位側から順に、1・2・4・8・16 ビットずつ右へずらしてマスクを重ねる",
    "ループを使わず、固定回数のシフトとマスクだけで行う"
  ],
  "引数": {
    "v": "偶数位置に座標のビットが並んだ 64 ビットの値"
  },
  "戻り値": {
    "集めた結果": "各ビットを連続した下位 32 ビットに詰めた値"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["morton_decode2 の内部でだけ使う", "spread32 の逆操作"]
}
*/
inline std::uint32_t compact32(std::uint64_t v) {
    // 奇数位置のビットを捨て、偶数位置のビットを段ごとに詰める
    std::uint64_t x = v & 0x5555555555555555ULL;
    x = (x | (x >> 1)) & 0x3333333333333333ULL;
    x = (x | (x >> 2)) & 0x0F0F0F0F0F0F0F0FULL;
    x = (x | (x >> 4)) & 0x00FF00FF00FF00FFULL;
    x = (x | (x >> 8)) & 0x0000FFFF0000FFFFULL;
    x = (x | (x >> 16)) & 0x00000000FFFFFFFFULL;
    return static_cast<std::uint32_t>(x);
}

}  // namespace jp_morton_detail

/*
{
  "責務": { "morton_encode2": "二つの 32 ビット座標を Z 順の 64 ビット符号に変換する" },
  "処理": [
    "x を偶数ビット位置に広げる",
    "y を奇数ビット位置に広げて 1 ビット左へずらす",
    "二つを OR して返す"
  ],
  "引数": {
    "x": "横の座標。下位ビットが符号の偶数ビットになる",
    "y": "縦の座標。下位ビットが符号の奇数ビットになる"
  },
  "戻り値": {
    "符号": "x と y のビットを交互に並べた 64 ビットの値"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "(1,0) は 1、(0,1) は 2、(1,1) は 3 になる",
    "morton_decode2 で元の座標に戻せる"
  ]
}
*/
inline std::uint64_t morton_encode2(std::uint32_t x, std::uint32_t y) {
    // x は偶数ビット、y は奇数ビットに置く
    return jp_morton_detail::spread32(x) | (jp_morton_detail::spread32(y) << 1);
}

/*
{
  "責務": { "morton_decode2": "Z 順の 64 ビット符号を二つの 32 ビット座標に戻す" },
  "処理": [
    "偶数ビットを集めて x を得る",
    "奇数ビットを集めて y を得る（1 ビット右へずらしてから集める）"
  ],
  "引数": {
    "code": "morton_encode2 が返した 64 ビットの符号"
  },
  "戻り値": {
    "座標": "first が x、second が y の std::pair<std::uint32_t, std::uint32_t>"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["例外は投げない。任意の 64 ビット値を受け取れる"]
}
*/
inline std::pair<std::uint32_t, std::uint32_t> morton_decode2(std::uint64_t code) {
    // 偶数ビットが x、奇数ビットが y に対応する
    const std::uint32_t x = jp_morton_detail::compact32(code);
    const std::uint32_t y = jp_morton_detail::compact32(code >> 1);
    return std::make_pair(x, y);
}

/*
{
  "責務": { "モートン符号化2": "morton_encode2 の日本語の別名" },
  "処理": ["morton_encode2 をそのまま呼び出して結果を返す"],
  "引数": {
    "x": "横の座標",
    "y": "縦の座標"
  },
  "戻り値": {
    "符号": "morton_encode2(x, y) と同じ 64 ビットの値"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["同名の別名。動作は morton_encode2 と同一"]
}
*/
inline std::uint64_t モートン符号化2(std::uint32_t x, std::uint32_t y) {
    // 英語名の関数へ委譲する
    return morton_encode2(x, y);
}

/*
{
  "責務": { "モートン復号2": "morton_decode2 の日本語の別名" },
  "処理": ["morton_decode2 をそのまま呼び出して結果を返す"],
  "引数": {
    "code": "Z 順の 64 ビット符号"
  },
  "戻り値": {
    "座標": "morton_decode2(code) と同じ std::pair<std::uint32_t, std::uint32_t>"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["同名の別名。動作は morton_decode2 と同一"]
}
*/
inline std::pair<std::uint32_t, std::uint32_t> モートン復号2(std::uint64_t code) {
    // 英語名の関数へ委譲する
    return morton_decode2(code);
}

#endif  // OLJ_JP_MORTON_HPP
