#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace jp_bit_rank {

namespace detail {

/*
{
  "責務": { "popcount64": "64 ビットの値の中で 1 になっているビットの個数を数える" },
  "処理": [
    "2 ビットずつ、4 ビットずつ、と隣り合う区画の 1 の個数を足し合わせる（SWAR 法）",
    "最後に 8 ビットの区画の和を、上位へ寄せて 1 バイトの総和を取り出す"
  ],
  "引数": {
    "x": "1 の個数を数える 64 ビットの値"
  },
  "戻り値": { "count": "x の中の 1 のビットの個数（0 から 64）" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "std::popcount は C++20 のため使わず、C++17 で動く形にしている",
    "コンパイラ固有の組み込み関数に依存しない"
  ]
}
*/
inline std::size_t popcount64(std::uint64_t x) {
    // 2 ビットごとの 1 の個数を、隣り合う 2 ビットの和として求める
    x = x - ((x >> 1U) & 0x5555555555555555ULL);
    // 4 ビットごとの和
    x = (x & 0x3333333333333333ULL) + ((x >> 2U) & 0x3333333333333333ULL);
    // 8 ビットごとの和
    x = (x + (x >> 4U)) & 0x0F0F0F0F0F0F0F0FULL;
    // 上位の 8 ビットへ各バイトの和を集めて取り出す
    return static_cast<std::size_t>((x * 0x0101010101010101ULL) >> 56U);
}

}  // namespace detail

/*
{
  "責務": { "bit_rank": "ビット列の rank（先頭からの 1 の個数）と select（k 番目の 1 の位置）を、ブロック単位の補助表で答える静的な構造" },
  "処理": [
    "ビット列を 64 ビットずつのブロックに詰める",
    "各ブロックより前にある 1 の個数の累積表を作る",
    "rank1 は累積表と、ブロック内の数え上げで答える",
    "select1 は累積表の二分探索と、ブロック内の探索で答える"
  ],
  "引数": {},
  "戻り値": {},
  "フィールド": {
    "size_": "元のビット列の長さ",
    "words_": "ビット列を 64 ビットずつ詰めた配列。末尾のブロックは余りを 0 で埋める",
    "prefix_": "prefix_[w] は、ブロック w より前にある 1 の個数。大きさは words_ の大きさ + 1",
    "ones_": "ビット列全体の 1 の個数"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "構築後は変更できない静的な構造。元のビット列は持たず、詰め直した表だけを持つ",
    "記憶量は、ビット列の長さの 1/64 程度の追加の表と、ビット列そのもの",
    "ブロック幅は 64 ビット"
  ]
}
*/
class bit_rank {
public:
    /*
    {
      "責務": { "bit_rank": "ビット列から補助の表を作る" },
      "処理": [
        "ビット列の長さを保存する",
        "1 のビットを 64 ビットずつのブロックに詰める",
        "ブロックごとに、前にある 1 の個数の累積を作る"
      ],
      "引数": {
        "bits": "構造を作る元のビット列。true を 1、false を 0 とみなす"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": {},
      "補足": ["空のビット列も作れる。その場合 rank1(0) は 0 を返す"]
    }
    */
    explicit bit_rank(const std::vector<bool>& bits)
        : size_(bits.size()), words_((bits.size() + 63U) / 64U, 0), prefix_(), ones_(0) {
        // ビットを 64 ビットずつのブロックへ詰める
        for (std::size_t i = 0; i < size_; ++i) {
            if (bits[i]) {
                words_[i / 64U] |= (1ULL << (i % 64U));
            }
        }
        // 各ブロックより前にある 1 の個数を累積する（末尾に全体の個数を入れるため大きさは +1）
        prefix_.assign(words_.size() + 1, 0);
        for (std::size_t w = 0; w < words_.size(); ++w) {
            prefix_[w + 1] = prefix_[w] + detail::popcount64(words_[w]);
        }
        ones_ = prefix_[words_.size()];
    }

    /*
    {
      "責務": { "rank1": "位置 0 から i - 1 までに含まれる 1 の個数を返す" },
      "処理": [
        "i が長さより大きければ std::out_of_range を投げる",
        "i の属するブロックより前の累積を取る",
        "同じブロック内で i より前にある 1 を数えて足す"
      ],
      "引数": {
        "i": "数える範囲の終わり（含まない）。0 以上、長さ以下"
      },
      "戻り値": { "count": "位置 0 から i - 1 までの 1 の個数" },
      "副作用": {},
      "エラー": {
        "std::out_of_range": "i が長さより大きい"
      },
      "補足": ["i が長さと同じときは、全体の 1 の個数を返す"]
    }
    */
    std::size_t rank1(std::size_t i) const {
        if (i > size_) {
            throw std::out_of_range("jp_bit_rank: rank1 の位置がビット列の長さを超えています");
        }
        // i の属するブロックの番号と、ブロック内の位置
        const std::size_t w = i / 64U;
        const std::size_t b = i % 64U;
        // ブロックの境界ちょうどなら、累積だけで答えられる
        if (b == 0) {
            return prefix_[w];
        }
        // ブロック内で位置 b より前の 1 を数える（b は 1 から 63 のため、マスクは正しく作れる）
        const std::uint64_t mask = (1ULL << b) - 1ULL;
        return prefix_[w] + detail::popcount64(words_[w] & mask);
    }

    /*
    {
      "責務": { "select1": "k 番目（0 始まり）の 1 のビットの位置を返す" },
      "処理": [
        "k が 1 の総数以上なら std::out_of_range を投げる",
        "累積表を二分探索して、k 番目の 1 を含むブロックを求める",
        "ブロック内で、残りの順番に当たる 1 の位置を求める"
      ],
      "引数": {
        "k": "求める 1 の順番（0 始まり）"
      },
      "戻り値": { "position": "k 番目の 1 の位置（0 始まり）" },
      "副作用": {},
      "エラー": {
        "std::out_of_range": "k が 1 の総数以上"
      },
      "補足": ["計算量は、ブロック数の対数とブロック内の 64 ビットの走査"]
    }
    */
    std::size_t select1(std::size_t k) const {
        if (k >= ones_) {
            throw std::out_of_range("jp_bit_rank: select1 の順番が 1 の総数以上です");
        }
        // prefix_[w] <= k < prefix_[w + 1] を満たすブロック w を探す。prefix_ は非減少
        const auto first = prefix_.begin();
        const auto last = prefix_.begin() + static_cast<std::ptrdiff_t>(words_.size());
        const auto it = std::upper_bound(first, last, k);
        const std::size_t w = static_cast<std::size_t>(it - first) - 1U;
        // ブロック内で、残りの順番（k - 前にある 1 の個数）に当たるビットを探す
        std::size_t remain = k - prefix_[w];
        const std::uint64_t word = words_[w];
        // 下のビットから 1 を数え、残りの順番に当たった位置を返す
        for (std::size_t pos = 0; pos < 64U; ++pos) {
            if (((word >> pos) & 1ULL) != 0) {
                if (remain == 0) {
                    return w * 64U + pos;
                }
                --remain;
            }
        }
        // 累積表と語の内容が食い違うことはないため、ここには到達しない
        return size_;
    }

    /*
    {
      "責務": { "size": "元のビット列の長さを返す" },
      "処理": ["保存しておいた長さを返す"],
      "引数": {},
      "戻り値": { "n": "元のビット列の長さ" },
      "副作用": {},
      "エラー": {},
      "補足": []
    }
    */
    std::size_t size() const {
        return size_;
    }

    /*
    {
      "責務": { "ones": "ビット列全体の 1 の個数を返す" },
      "処理": ["累積表の末尾の値を返す"],
      "引数": {},
      "戻り値": { "count": "ビット列全体の 1 の個数" },
      "副作用": {},
      "エラー": {},
      "補足": ["select1 の有効な範囲は 0 から ones() - 1"]
    }
    */
    std::size_t ones() const {
        return ones_;
    }

private:
    // 元のビット列の長さ
    std::size_t size_;
    // ビット列を 64 ビットずつ詰めた配列
    std::vector<std::uint64_t> words_;
    // ブロックより前にある 1 の個数の累積（大きさは words_ の大きさ + 1）
    std::vector<std::size_t> prefix_;
    // ビット列全体の 1 の個数
    std::size_t ones_;
};

/*
{
  "責務": { "構築": "ビット列から bit_rank を作る（日本語の別名）" },
  "処理": ["bit_rank のコンストラクタを呼び、結果を返す"],
  "引数": {
    "bits": "構造を作る元のビット列"
  },
  "戻り値": { "rank": "補助の表を持つ bit_rank" },
  "副作用": {},
  "エラー": {},
  "補足": ["bit_rank(bits) と同じ結果になる"]
}
*/
inline bit_rank 構築(const std::vector<bool>& bits) {
    return bit_rank(bits);
}

/*
{
  "責務": { "一の個数": "位置 0 から i - 1 までの 1 の個数を返す（rank1 の日本語の別名）" },
  "処理": ["rank.rank1(i) の結果を返す"],
  "引数": {
    "rank": "問い合わせ先の bit_rank",
    "i": "数える範囲の終わり（含まない）"
  },
  "戻り値": { "count": "位置 0 から i - 1 までの 1 の個数" },
  "副作用": {},
  "エラー": {
    "std::out_of_range": "i が長さより大きい"
  },
  "補足": ["1 の個数の「1」は、数字の 1 と区別するため漢数字の一を使う"]
}
*/
inline std::size_t 一の個数(const bit_rank& rank, std::size_t i) {
    return rank.rank1(i);
}

/*
{
  "責務": { "k番目の一": "k 番目（0 始まり）の 1 の位置を返す（select1 の日本語の別名）" },
  "処理": ["rank.select1(k) の結果を返す"],
  "引数": {
    "rank": "問い合わせ先の bit_rank",
    "k": "求める 1 の順番（0 始まり）"
  },
  "戻り値": { "position": "k 番目の 1 の位置（0 始まり）" },
  "副作用": {},
  "エラー": {
    "std::out_of_range": "k が 1 の総数以上"
  },
  "補足": ["識別子は数字で始められないため、先頭を k にしている"]
}
*/
inline std::size_t k番目の一(const bit_rank& rank, std::size_t k) {
    return rank.select1(k);
}

}  // namespace jp_bit_rank
