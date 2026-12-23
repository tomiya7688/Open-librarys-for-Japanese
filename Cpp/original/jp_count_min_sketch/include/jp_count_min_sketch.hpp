#pragma once

#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_count_min_sketch {

namespace detail {

// FNV-1a 64 ビット版の offset basis（出典の手法の説明に基づく定数）
constexpr std::uint64_t kFnvOffsetBasis = 14695981039346656037ULL;
// FNV-1a 64 ビット版の prime（出典の手法の説明に基づく定数）
constexpr std::uint64_t kFnvPrime = 1099511628211ULL;

/*
{
  "責務": { "fnv1a_row": "行の種と文字列から、FNV-1a 64 ビットのハッシュ値を求める" },
  "処理": [
    "offset basis を初期値にする",
    "種の 8 バイトを、下位バイトから順に 1 バイトずつ混ぜる",
    "文字列の各バイトを 1 バイトずつ混ぜる",
    "最後の状態をハッシュ値として返す"
  ],
  "引数": {
    "bytes": "ハッシュする文字列（バイト列）",
    "seed": "行ごとに異なる種"
  },
  "戻り値": { "hash": "64 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "種を先頭に混ぜるので、同じ文字列でも行ごとに別の位置になる",
    "XOR の後に prime を掛ける FNV-1a の順序を守る"
  ]
}
*/
inline std::uint64_t fnv1a_row(std::string_view bytes, std::uint64_t seed) {
  // ハッシュの現在の状態
  std::uint64_t hash = kFnvOffsetBasis;
  // 種を 8 バイト分、下位から混ぜる
  for (std::size_t i = 0; i < 8; ++i) {
    // 種の i 番目のバイト
    const auto byte = static_cast<std::uint8_t>((seed >> (i * 8)) & 0xFFU);
    hash ^= static_cast<std::uint64_t>(byte);
    hash *= kFnvPrime;
  }
  // 文字列の各バイトを順に混ぜる
  for (const char ch : bytes) {
    // 符号なしのバイト値（負の char を避けるため変換する）
    const auto byte = static_cast<std::uint8_t>(ch);
    hash ^= static_cast<std::uint64_t>(byte);
    hash *= kFnvPrime;
  }
  return hash;
}

}  // namespace detail

/*
{
  "責務": { "count_min_sketch": "文字列の出現回数を、幅と深さで決まる小さな表に近似して記録し、推定値を返す" },
  "フィールド": {
    "width_": "1 行あたりの列数（1 以上）",
    "depth_": "行数（1 以上）。種の個数も兼ねる",
    "cells_": "width_ * depth_ 個の計数値を行優先で並べた表"
  },
  "処理": [
    "幅と深さが 1 以上かを確かめて表を確保する",
    "add で、行ごとに決まる列の計数値へ件数を加える",
    "estimate で、各行の計数値の最小値を推定値として返す"
  ],
  "補足": [
    "推定値は真の出現回数以上になる（衝突があると過大になるが、過小にはならない）",
    "計数値は飽和する（UINT64_MAX で止まる）",
    "所有権は std::vector だけで持ち、生ポインタは使わない"
  ]
}
*/
class count_min_sketch {
 public:
  /*
  {
    "責務": { "count_min_sketch": "幅と深さを指定して、空の表を作る" },
    "処理": [
      "width と depth が 1 以上かを確かめる",
      "width * depth がオーバーフローしないかを確かめる",
      "width * depth 個の 0 で表を確保する"
    ],
    "引数": {
      "width": "1 行あたりの列数（1 以上）",
      "depth": "行数（1 以上）"
    },
    "戻り値": [],
    "副作用": {},
    "エラー": {
      "std::invalid_argument": "width または depth が 0 のとき",
      "std::length_error": "width * depth が size_t に収まらないとき"
    },
    "補足": ["表の確保に失敗したときは std::bad_alloc を送出する（標準の挙動）"]
  }
  */
  count_min_sketch(std::size_t width, std::size_t depth)
      : width_(width), depth_(depth) {
    // 幅と深さは 1 以上でなければならない
    if (width_ == 0 || depth_ == 0) {
      throw std::invalid_argument("count_min_sketch: width と depth は 1 以上にしてください");
    }
    // 全体の大きさが size_t に収まるかを確かめる
    if (width_ > std::numeric_limits<std::size_t>::max() / depth_) {
      throw std::length_error("count_min_sketch: width * depth が大きすぎます");
    }
    // 行優先の表を 0 で確保する
    cells_.assign(width_ * depth_, 0);
  }

  /*
  {
    "責務": { "add": "文字列の出現回数を count だけ加える" },
    "処理": [
      "count が 0 なら何もしない",
      "各行 r について、ハッシュから列位置を決める",
      "該当する計数値へ count を加える（UINT64_MAX で飽和させる）"
    ],
    "引数": {
      "bytes": "数える文字列（バイト列）",
      "count": "加える件数"
    },
    "戻り値": [],
    "副作用": { "表": "各行の計数値を更新する" },
    "エラー": {},
    "補足": ["同じ文字列を複数回入れると、その分だけ計数値が増える"]
  }
  */
  void add(std::string_view bytes, std::uint64_t count) {
    // 件数が 0 なら表を変えない
    if (count == 0) {
      return;
    }
    // 各行の計数値を 1 つずつ更新する
    for (std::size_t row = 0; row < depth_; ++row) {
      // 行の列位置
      const std::size_t index = cell_index(bytes, row);
      // 飽和加算。オーバーフローで小さい値に戻らないようにする
      std::uint64_t& cell = cells_[index];
      if (cell > std::numeric_limits<std::uint64_t>::max() - count) {
        cell = std::numeric_limits<std::uint64_t>::max();
      } else {
        cell += count;
      }
    }
  }

  /*
  {
    "責務": { "estimate": "文字列の出現回数の推定値を返す（真の値以上）" },
    "処理": [
      "各行について、文字列に対応する計数値を読む",
      "読んだ計数値のうち最小のものを返す"
    ],
    "引数": {
      "bytes": "推定する文字列（バイト列）"
    },
    "戻り値": { "estimate": "推定の出現回数。一度も入れていなければ 0 に近い値になる" },
    "副作用": {},
    "エラー": {},
    "補足": ["衝突が無ければ真の値と一致する", "表は変更しない"]
  }
  */
  std::uint64_t estimate(std::string_view bytes) const {
    // 最小値の初期値は、取りうる最大値にする
    std::uint64_t best = std::numeric_limits<std::uint64_t>::max();
    // 各行の計数値の最小を探す
    for (std::size_t row = 0; row < depth_; ++row) {
      // 行の列位置
      const std::size_t index = cell_index(bytes, row);
      if (cells_[index] < best) {
        best = cells_[index];
      }
    }
    return best;
  }

  /*
  {
    "責務": { "width": "1 行あたりの列数を返す" },
    "処理": ["保持している幅をそのまま返す"],
    "引数": {},
    "戻り値": { "width": "列数" },
    "副作用": {},
    "エラー": {},
    "補足": []
  }
  */
  std::size_t width() const { return width_; }

  /*
  {
    "責務": { "depth": "行数を返す" },
    "処理": ["保持している深さをそのまま返す"],
    "引数": {},
    "戻り値": { "depth": "行数" },
    "副作用": {},
    "エラー": {},
    "補足": []
  }
  */
  std::size_t depth() const { return depth_; }

 private:
  /*
  {
    "責務": { "cell_index": "行と文字列から、表の中の位置を求める" },
    "処理": [
      "行の種を使って FNV-1a のハッシュ値を求める",
      "ハッシュ値を幅で割った余りを列位置にする",
      "行の先頭位置を足して表の添字にする"
    ],
    "引数": {
      "bytes": "位置を求める文字列（バイト列）",
      "row": "行番号（0 以上 depth_ 未満）"
    },
    "戻り値": { "index": "cells_ の添字" },
    "副作用": {},
    "エラー": {},
    "補足": ["行番号をそのまま種に使うので、行ごとに別のハッシュ関数になる"]
  }
  */
  std::size_t cell_index(std::string_view bytes, std::size_t row) const {
    // 行の種（行番号を 64 ビットにしたもの）
    const auto seed = static_cast<std::uint64_t>(row);
    // 文字列と種から求めたハッシュ値
    const std::uint64_t hash = detail::fnv1a_row(bytes, seed);
    // 列位置
    const auto column = static_cast<std::size_t>(hash % static_cast<std::uint64_t>(width_));
    return row * width_ + column;
  }

  // 1 行あたりの列数（1 以上）
  std::size_t width_;
  // 行数（1 以上）
  std::size_t depth_;
  // 計数値の表（行優先）
  std::vector<std::uint64_t> cells_;
};

}  // namespace jp_count_min_sketch
