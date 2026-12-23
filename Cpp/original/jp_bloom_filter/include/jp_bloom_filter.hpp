#pragma once

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_bloom_filter {

namespace detail {

// FNV-1a（64 ビット）の素数
inline constexpr std::uint64_t kFnvPrime = 0x100000001b3ULL;
// 1 つ目のハッシュの種（FNV-1a の標準のオフセット基底）
inline constexpr std::uint64_t kSeedA = 0xcbf29ce484222325ULL;
// 2 つ目のハッシュの種（1 つ目と違う値にして、2 つのハッシュを別々の値にする）
inline constexpr std::uint64_t kSeedB = 0x84222325cbf29ce4ULL;

/*
{
  "責務": { "fnv1a64": "バイト列を、与えられた種から FNV-1a（64 ビット）でハッシュする" },
  "処理": [
    "状態を種の値にする",
    "各バイトを状態へ XOR し、FNV の素数を掛ける",
    "最後の状態をハッシュ値として返す"
  ],
  "引数": {
    "bytes": "ハッシュする UTF-8 のバイト列",
    "seed": "ハッシュの初期状態（種）"
  },
  "戻り値": { "hash": "64 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": [ "種が違えば、同じ入力でも違うハッシュ値になる" ]
}
*/
inline std::uint64_t fnv1a64(std::string_view bytes, std::uint64_t seed) {
  // ハッシュの状態。種から始める
  std::uint64_t h = seed;
  for (const char ch : bytes) {
    // 符号付きの値にならないように、1 バイトを符号なしとして扱う
    h ^= static_cast<std::uint64_t>(static_cast<unsigned char>(ch));
    h *= kFnvPrime;
  }
  return h;
}

}  // namespace detail

/*
{
  "責務": { "bloom_filter": "文字列の集合を Bloom フィルタのビット配列で保持し、含まれる可能性を判定する" },
  "フィールド": {
    "bit_count_": "ビット数 m（1 以上）",
    "hash_count_": "1 つの文字列から作るビット位置の個数 k（1 以上）",
    "words_": "ビット配列。64 ビットごとに 1 つの語を使う"
  },
  "処理": [
    "コンストラクタで m と k が 0 でないことを確かめ、ビット配列を 0 で確保する",
    "insert で 2 つのハッシュから k 個の位置を作り、そのビットを 1 にする",
    "possibly_contains で同じ k 個の位置がすべて 1 かを調べる"
  ],
  "補足": [
    "偽陰性は起きない（追加した文字列は必ず true になる）",
    "偽陽性は起きうる（追加していない文字列が true になることがある）",
    "文字列の内容は保持しないので、元の文字列は取り出せない"
  ]
}
*/
class bloom_filter {
public:
  /*
  {
    "責務": { "bloom_filter": "ビット数と個数を指定して、空のフィルタを作る" },
    "処理": [
      "bit_count と hash_count のどちらかが 0 なら例外を投げる",
      "ビット数を 64 で割って切り上げた語数のビット配列を 0 で確保する"
    ],
    "引数": {
      "bit_count": "ビット数 m（1 以上）",
      "hash_count": "ハッシュの個数 k（1 以上）"
    },
    "戻り値": {},
    "副作用": {},
    "エラー": { "std::invalid_argument": "bit_count または hash_count が 0 のとき" },
    "補足": []
  }
  */
  bloom_filter(std::size_t bit_count, std::size_t hash_count)
      : bit_count_(bit_count),
        hash_count_(hash_count),
        words_((bit_count + 63) / 64, 0) {
    // 0 のフィルタは意味がないので、作る時点で弾く
    if (bit_count == 0 || hash_count == 0) {
      throw std::invalid_argument(
          "jp_bloom_filter: bit_count と hash_count は 1 以上にしてください");
    }
  }

  /*
  {
    "責務": { "insert": "文字列を集合へ追加する" },
    "処理": [
      "2 つの種で FNV-1a のハッシュを作る",
      "二重ハッシュで k 個のビット位置を作り、それぞれのビットを 1 にする"
    ],
    "引数": {
      "bytes": "追加する UTF-8 のバイト列（空でもよい）"
    },
    "戻り値": {},
    "副作用": { "words_": "作った k 個のビット位置を 1 にする" },
    "エラー": {},
    "補足": [ "同じ文字列を何度 insert してもよい" ]
  }
  */
  void insert(std::string_view bytes) {
    // 1 つ目と 2 つ目のハッシュ値
    const std::uint64_t h1 = detail::fnv1a64(bytes, detail::kSeedA);
    const std::uint64_t h2 = detail::fnv1a64(bytes, detail::kSeedB);
    for (std::size_t i = 0; i < hash_count_; ++i) {
      // i 番目のビット位置
      const std::size_t pos = position(h1, h2, i);
      words_[pos / 64] |= std::uint64_t{1} << (pos % 64);
    }
  }

  /*
  {
    "責務": { "possibly_contains": "文字列が集合に含まれる可能性があるかを判定する" },
    "処理": [
      "insert と同じ方法で k 個のビット位置を作る",
      "1 つでも 0 のビットがあれば false を返す",
      "すべて 1 なら true を返す"
    ],
    "引数": {
      "bytes": "調べる UTF-8 のバイト列"
    },
    "戻り値": {
      "result": "含まれる可能性があれば true。含まれないなら必ず false"
    },
    "副作用": {},
    "エラー": {},
    "補足": [ "true は偽陽性の可能性があるので、確実な判定ではない" ]
  }
  */
  bool possibly_contains(std::string_view bytes) const {
    // 1 つ目と 2 つ目のハッシュ値
    const std::uint64_t h1 = detail::fnv1a64(bytes, detail::kSeedA);
    const std::uint64_t h2 = detail::fnv1a64(bytes, detail::kSeedB);
    for (std::size_t i = 0; i < hash_count_; ++i) {
      // i 番目のビット位置
      const std::size_t pos = position(h1, h2, i);
      if ((words_[pos / 64] & (std::uint64_t{1} << (pos % 64))) == 0) {
        // 0 のビットが 1 つでもあれば、集合に入っていない
        return false;
      }
    }
    return true;
  }

  /*
  {
    "責務": { "expected_false_positive_rate": "n 件を入れたときの偽陽性率を、近似式で求める" },
    "処理": [
      "ビット数 m、個数 k、件数 n を double にする",
      "(1 - e^{-kn/m})^k を計算して返す"
    ],
    "引数": {
      "n": "入れた文字列の件数（重複を除いた数の見込み）"
    },
    "戻り値": {
      "rate": "偽陽性率の近似値（0 以上 1 以下）"
    },
    "副作用": {},
    "エラー": {},
    "補足": [
      "n が 0 のときは 0 を返す",
      "標準的な近似であり、実際の値とはずれることがある"
    ]
  }
  */
  double expected_false_positive_rate(std::size_t n) const {
    // 計算用の実数
    const double m = static_cast<double>(bit_count_);
    const double k = static_cast<double>(hash_count_);
    const double count = static_cast<double>(n);
    // ビットが 1 になる割合の近似
    const double filled = 1.0 - std::exp(-k * count / m);
    return std::pow(filled, k);
  }

private:
  /*
  {
    "責務": { "position": "二重ハッシュで i 番目のビット位置を求める" },
    "処理": [
      "h1 + i * h2 を 64 ビットの範囲で計算する",
      "ビット数 m で割った余りを返す"
    ],
    "引数": {
      "h1": "1 つ目のハッシュ値",
      "h2": "2 つ目のハッシュ値",
      "i": "何番目の位置か（0 から始まる）"
    },
    "戻り値": {
      "pos": "0 以上 m 未満のビット位置"
    },
    "副作用": {},
    "エラー": {},
    "補足": [ "64 ビットを超えた分は切り捨てる（符号なしの剰余演算として意図した動作）" ]
  }
  */
  std::size_t position(std::uint64_t h1, std::uint64_t h2, std::size_t i) const {
    // 64 ビットの範囲で求めた位置
    const std::uint64_t mixed = h1 + static_cast<std::uint64_t>(i) * h2;
    return static_cast<std::size_t>(mixed % static_cast<std::uint64_t>(bit_count_));
  }

  // ビット数 m
  std::size_t bit_count_;
  // ハッシュの個数 k
  std::size_t hash_count_;
  // ビット配列（1 語が 64 ビット）
  std::vector<std::uint64_t> words_;
};

}  // namespace jp_bloom_filter
