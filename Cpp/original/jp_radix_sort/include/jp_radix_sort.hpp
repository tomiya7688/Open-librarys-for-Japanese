#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace jp_radix_sort {

namespace detail {

// 1 回の計数ソートで使う区画の数（8 ビットの値は 0 から 255 の 256 種類）
inline constexpr std::size_t kBuckets = 256;

/*
{
  "責務": { "digit_of": "32 ビットの値から、指定した位置の 8 ビット分の値（0 から 255）を取り出す" },
  "処理": [
    "値を shift ビット右へずらす",
    "下位 8 ビットだけを残す"
  ],
  "引数": {
    "value": "桁を取り出す元の値",
    "shift": "取り出す桁の下端のビット位置（0、8、16、24 のいずれか）"
  },
  "戻り値": { "digit": "取り出した 8 ビットの値。0 から 255 の範囲" },
  "副作用": {},
  "エラー": {},
  "補足": ["shift が 24 を超えると 0 になるだけで、例外は投げない"]
}
*/
inline std::size_t digit_of(std::uint32_t value, unsigned int shift) {
    // 指定した桁を下位 8 ビットへ寄せ、それ以外のビットを捨てる
    return static_cast<std::size_t>((value >> shift) & 0xFFU);
}

/*
{
  "責務": { "counting_pass": "指定した 8 ビットの桁を見て、安定な計数ソートを 1 回行う" },
  "処理": [
    "各区画に入る要素数を数える",
    "数を先頭からの累積に直し、各区画の書き込み開始位置にする",
    "入力を先頭から順に読み、対応する区画の次の位置へ書き込む（同じ区画では入力の順序を保つ）"
  ],
  "引数": {
    "src": "並べ替える前の値の列（読み取りのみ）",
    "dst": "並べ替えた結果を書き込む列。src と同じ大きさであること",
    "shift": "今回の並べ替えで見る 8 ビットの桁の下端のビット位置"
  },
  "戻り値": [],
  "副作用": { "dst": "並べ替えた結果で上書きする" },
  "エラー": {},
  "補足": [
    "内部で std::array を使い、動的な確保は行わない",
    "同じ桁の要素の相対順序を変えないため、LSD 基数ソートの各回で安定性が保たれる"
  ]
}
*/
inline void counting_pass(const std::vector<std::uint32_t>& src, std::vector<std::uint32_t>& dst, unsigned int shift) {
    // 各区画に入る要素数（後で書き込み開始位置へ変える）
    std::array<std::size_t, kBuckets> offset{};
    for (const std::uint32_t value : src) {
        ++offset[digit_of(value, shift)];
    }
    // 要素数を先頭からの累積に直し、各区画の先頭位置にする
    std::size_t total = 0;
    for (std::size_t d = 0; d < kBuckets; ++d) {
        const std::size_t count = offset[d];
        offset[d] = total;
        total += count;
    }
    // 入力を先頭から読み、区画ごとの次の位置へ書き込む（安定な並べ替え）
    for (const std::uint32_t value : src) {
        const std::size_t d = digit_of(value, shift);
        dst[offset[d]] = value;
        ++offset[d];
    }
}

}  // namespace detail

/*
{
  "責務": { "radix_sort": "非負の 32 ビット整数の列を、LSD 基数ソートで昇順に並べた新しい vector を返す" },
  "処理": [
    "入力を複製して作業用の列を用意する",
    "下位の 8 ビットから上位へ、8 ビットずつ 4 回の安定な計数ソートを行う",
    "並べ替えた作業用の列を返す"
  ],
  "引数": {
    "values": "並べ替える値の列。変更せず、そのまま読むだけ"
  },
  "戻り値": {
    "sorted": "値を昇順に並べた新しい vector。大きさは values と同じ"
  },
  "副作用": {},
  "エラー": {
    "std::bad_alloc": "作業用の列の確保に失敗したとき（例外はこの場合だけ）"
  },
  "補足": [
    "同じ値の順序は元の順序を保つ（ただし値が同じなら区別できないため、外からは観測できない）",
    "計算量は要素数を n とすると O(n)（桁数 4 と区画数 256 は定数）",
    "追加の作業領域として、入力と同じ大きさの列を 1 つ使う"
  ]
}
*/
inline std::vector<std::uint32_t> radix_sort(const std::vector<std::uint32_t>& values) {
    // 作業用の列。計数ソートごとに入力と出力を入れ替える
    std::vector<std::uint32_t> src(values);
    std::vector<std::uint32_t> dst(values.size());
    // 下位の 8 ビットから上位へ、4 回の安定な計数ソートを行う
    for (unsigned int pass = 0; pass < 4; ++pass) {
        detail::counting_pass(src, dst, pass * 8U);
        src.swap(dst);
    }
    // 4 回なので、最後に並べ替えた結果は src にある
    return src;
}

/*
{
  "責務": { "基数ソート": "radix_sort の日本語の別名。同じ結果を返す" },
  "処理": [
    "radix_sort へそのまま渡す"
  ],
  "引数": {
    "values": "並べ替える値の列。変更しない"
  },
  "戻り値": {
    "sorted": "値を昇順に並べた新しい vector"
  },
  "副作用": {},
  "エラー": {
    "std::bad_alloc": "作業用の列の確保に失敗したとき"
  },
  "補足": ["radix_sort と同じ動作。日本語の名前で呼びたいときに使う"]
}
*/
inline std::vector<std::uint32_t> 基数ソート(const std::vector<std::uint32_t>& values) {
    return radix_sort(values);
}

}  // namespace jp_radix_sort
