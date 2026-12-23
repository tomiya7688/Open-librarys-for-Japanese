#pragma once

#include <algorithm>
#include <cstddef>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_suffix_array {

namespace detail {

/*
{
  "責務": { "check_sa_size": "接尾辞配列の大きさが、文字列の大きさと一致するかを検査する" },
  "処理": [
    "sa の大きさと bytes の大きさを比べる",
    "違えば std::invalid_argument を投げる"
  ],
  "引数": {
    "bytes": "元の UTF-8 のバイト列",
    "sa": "検査する接尾辞配列"
  },
  "戻り値": [],
  "副作用": {},
  "エラー": { "std::invalid_argument": "sa の大きさが bytes の大きさと違う" },
  "補足": ["build_lcp と contains の入口で使う"]
}
*/
inline void check_sa_size(std::string_view bytes, const std::vector<std::size_t>& sa) {
    // sa の大きさが文字列と違えば、以降の処理で範囲外を読むため、ここで止める
    if (sa.size() != bytes.size()) {
        throw std::invalid_argument("jp_suffix_array: sa の大きさが文字列の大きさと違います");
    }
}

}  // namespace detail

/*
{
  "責務": { "build_suffix_array": "文字列の接尾辞の開始位置を、接尾辞の辞書順に並べた配列を作る" },
  "処理": [
    "各位置の順位を、そのバイトの値で初期化する",
    "長さ k の順位の組（前半 k 文字と後半 k 文字の順位）で接尾辞を並べ替える",
    "並べ替えた結果で順位を付け直し、全部の順位が異なれば終了する",
    "k を 2 倍にして並べ替えを繰り返す（倍加法）"
  ],
  "引数": {
    "bytes": "接尾辞を作る UTF-8 のバイト列（バイト単位で扱う）"
  },
  "戻り値": { "sa": "接尾辞の開始位置を辞書順に並べた配列。空文字列なら空" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "計算量は O(n log^2 n)。並べ替えには std::sort を使う",
    "同じ内容の接尾辞がないため、順位は必ず一意に決まる",
    "バイトの大小は unsigned char の値で比べる"
  ]
}
*/
inline std::vector<std::size_t> build_suffix_array(std::string_view bytes) {
    const std::size_t n = bytes.size();
    std::vector<std::size_t> sa(n);
    // 各位置の順位。最初は 1 バイトの値で決める（符号の影響を避けるため unsigned char で読む）
    std::vector<std::size_t> rank(n);
    for (std::size_t i = 0; i < n; ++i) {
        sa[i] = i;
        rank[i] = static_cast<unsigned char>(bytes[i]);
    }
    if (n <= 1) {
        return sa;
    }
    // 並べ替えの比較に使う長さ。1 から 2 倍ずつ増やす
    for (std::size_t k = 1;; k *= 2) {
        // 後半の順位（範囲外は 0、範囲内は順位 + 1）
        auto second_key = [&rank, n, k](std::size_t i) -> std::size_t {
            return (i + k < n) ? rank[i + k] + 1 : 0;
        };
        // 前半と後半の順位の組で並べ替える
        std::vector<std::size_t> second(n);
        for (std::size_t i = 0; i < n; ++i) {
            second[i] = second_key(i);
        }
        std::sort(sa.begin(), sa.end(), [&rank, &second](std::size_t a, std::size_t b) {
            if (rank[a] != rank[b]) {
                return rank[a] < rank[b];
            }
            return second[a] < second[b];
        });
        // 並べ替えた結果で順位を付け直す
        std::vector<std::size_t> next_rank(n);
        next_rank[sa[0]] = 0;
        for (std::size_t i = 1; i < n; ++i) {
            const std::size_t prev = sa[i - 1];
            const std::size_t cur = sa[i];
            const bool same = rank[prev] == rank[cur] && second[prev] == second[cur];
            next_rank[cur] = next_rank[prev] + (same ? 0 : 1);
        }
        rank.swap(next_rank);
        // 全部の順位が異なれば、並びは確定している
        if (rank[sa[n - 1]] == n - 1) {
            break;
        }
    }
    return sa;
}

/*
{
  "責務": { "build_lcp": "隣り合う接尾辞の最長共通接頭辞の長さを、Kasai 法で求める" },
  "処理": [
    "各接尾辞の位置から、接尾辞配列の中の位置（逆引き）を作る",
    "文字列の先頭から順に、一致する長さ h を求める",
    "h は 1 つ前の位置の一致長から 1 減らした値を初期値にして、一致が続く分だけ増やす",
    "求めた値を、接尾辞配列の位置の場所に書く"
  ],
  "引数": {
    "bytes": "元の UTF-8 のバイト列",
    "sa": "bytes の接尾辞配列（build_suffix_array の結果）"
  },
  "戻り値": { "lcp": "lcp[r] は sa[r - 1] と sa[r] の最長共通接頭辞の長さ。lcp[0] は 0。空なら空" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "sa の大きさが bytes と違う、または sa の値が範囲外か重複している"
  },
  "補足": [
    "sa が接尾辞配列でなければ結果は意味を持たないが、範囲外の読み取りが起きないように値を検査する",
    "計算量は O(n)"
  ]
}
*/
inline std::vector<std::size_t> build_lcp(std::string_view bytes, const std::vector<std::size_t>& sa) {
    detail::check_sa_size(bytes, sa);
    const std::size_t n = bytes.size();
    // sa が順列（0 から n - 1 を 1 回ずつ含む）かを確かめる
    std::vector<bool> seen(n, false);
    for (std::size_t p : sa) {
        if (p >= n || seen[p]) {
            throw std::invalid_argument("jp_suffix_array: sa が接尾辞配列ではありません");
        }
        seen[p] = true;
    }
    std::vector<std::size_t> lcp(n, 0);
    if (n == 0) {
        return lcp;
    }
    // 開始位置から、接尾辞配列の中の位置を引けるようにする
    std::vector<std::size_t> inv(n, 0);
    for (std::size_t r = 0; r < n; ++r) {
        inv[sa[r]] = r;
    }
    // 直前の位置との一致長。位置を 1 つ進めると、一致長は 1 以上減らさずに済む（Kasai 法の性質）
    std::size_t h = 0;
    for (std::size_t i = 0; i < n; ++i) {
        if (inv[i] == 0) {
            // 辞書順で最初の接尾辞は、前と比べる相手がいない
            h = 0;
            continue;
        }
        // 接尾辞配列で 1 つ前にある接尾辞の開始位置
        const std::size_t j = sa[inv[i] - 1];
        while (i + h < n && j + h < n && bytes[i + h] == bytes[j + h]) {
            ++h;
        }
        lcp[inv[i]] = h;
        if (h > 0) {
            --h;
        }
    }
    return lcp;
}

/*
{
  "責務": { "contains": "文字列の中に、部分文字列が含まれるかを接尾辞配列の二分探索で判定する" },
  "処理": [
    "sa の大きさが bytes と一致するかを検査する",
    "空のパターンは、常に含まれるとして true を返す",
    "接尾辞を pattern の長さに切り詰めた値を、pattern と比べて二分探索する",
    "見つかった位置の接尾辞が pattern で始まるかを確かめる"
  ],
  "引数": {
    "bytes": "検索対象の UTF-8 のバイト列",
    "sa": "bytes の接尾辞配列（build_suffix_array の結果）",
    "pattern": "探す部分文字列のバイト列"
  },
  "戻り値": { "found": "pattern が bytes の中にあれば true、なければ false" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "sa の大きさが bytes と違う" },
  "補足": [
    "計算量は O(m log n)。m は pattern の大きさ",
    "sa の中身が接尾辞配列でなければ結果は保証しない（範囲外の読み取りはしない）"
  ]
}
*/
inline bool contains(std::string_view bytes, const std::vector<std::size_t>& sa, std::string_view pattern) {
    detail::check_sa_size(bytes, sa);
    if (pattern.empty()) {
        return true;
    }
    const std::size_t m = pattern.size();
    // 接尾辞を m 文字に切り詰めて比べると、並びは単調になる。最初に pattern 以上になる位置を探す
    std::size_t lo = 0;
    std::size_t hi = sa.size();
    while (lo < hi) {
        const std::size_t mid = lo + (hi - lo) / 2;
        const std::size_t p = sa[mid];
        // 接尾辞の先頭 m 文字（文字列の終わりまで）と pattern を比べる
        if (bytes.substr(p, m).compare(pattern) < 0) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    if (lo == sa.size()) {
        return false;
    }
    // 見つかった接尾辞が pattern で始まれば含まれる
    return bytes.substr(sa[lo], m) == pattern;
}

}  // namespace jp_suffix_array
