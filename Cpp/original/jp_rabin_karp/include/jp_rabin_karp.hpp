#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_rabin_karp {

namespace detail {

/*
{
  "責務": { "kDefaultModulus": "通常の検索で使うハッシュの法（素数）" },
  "補足": ["2^32 未満の素数。積が 64 ビットに収まるよう、この上限を守る"]
}
*/
inline constexpr std::uint64_t kDefaultModulus = 1000000007ULL;

/*
{
  "責務": { "kDefaultBase": "通常の検索で使うローリングハッシュの基数" },
  "補足": ["文字（バイト）の値より大きい素数を使う"]
}
*/
inline constexpr std::uint64_t kDefaultBase = 131ULL;

/*
{
  "責務": { "byte_value": "1 バイトの文字を、符号なしの値として取り出す" },
  "処理": ["char を unsigned char として解釈する", "64 ビットの整数へ広げて返す"],
  "引数": { "c": "対象の 1 バイト" },
  "戻り値": { "value": "0 から 255 の値" },
  "補足": ["符号付き char の負の値を避けるため、unsigned char を経由する"]
}
*/
inline std::uint64_t byte_value(char c) {
    // 符号付き char による負の値を避けるため unsigned char を経由する
    return static_cast<std::uint64_t>(static_cast<unsigned char>(c));
}

/*
{
  "責務": { "rolling_search": "Rabin-Karp のローリングハッシュで一致候補を探し、直接比較で確かめて位置を返す" },
  "処理": [
    "pattern が空なら例外を投げる",
    "modulus が 0 または 2^32 以上なら例外を投げる",
    "pattern が text より長ければ空の結果を返す",
    "先頭文字を抜くための係数 base^(m-1) mod modulus を求める",
    "pattern と先頭の窓のハッシュを求める",
    "窓のハッシュが pattern と一致したら、直接比較で本当に一致するか確かめる",
    "一致したら位置を記録し、first_only なら終了する",
    "窓を 1 バイト進め、ローリングハッシュを更新する"
  ],
  "引数": {
    "text": "検索対象の文字列（UTF-8 を想定）",
    "pattern": "探す文字列（空でないこと）",
    "modulus": "ハッシュの法。テストで衝突を起こすために変えられる",
    "base": "ローリングハッシュの基数",
    "first_only": "true なら最初の一致だけを返す"
  },
  "戻り値": { "hits": "一致した開始位置（バイト単位）を昇順に並べた列" },
  "エラー": {
    "std::invalid_argument": "pattern が空、または modulus が 0 か 2^32 以上"
  },
  "補足": [
    "ハッシュが一致しても、直接比較で一致しなければ記録しない（偽の一致を返さないため）",
    "一致位置は重なりを含む全ての位置",
    "UTF-8 の文字の境界は、正しい UTF-8 同士なら必ず合う（バイト単位の一致が文字の途中に来ない）"
  ]
}
*/
inline std::vector<std::size_t> rolling_search(std::string_view text,
                                               std::string_view pattern,
                                               std::uint64_t modulus,
                                               std::uint64_t base,
                                               bool first_only) {
    if (pattern.empty()) {
        throw std::invalid_argument("jp_rabin_karp: pattern は空にできません");
    }
    // 積が 64 ビットに収まるよう、法は 2^32 未満に限る
    if (modulus == 0 || modulus >= (1ULL << 32)) {
        throw std::invalid_argument("jp_rabin_karp: modulus は 1 以上 2^32 未満にしてください");
    }

    std::vector<std::size_t> hits;
    const std::size_t n = text.size();
    const std::size_t m = pattern.size();
    if (m > n) {
        return hits;
    }

    const std::uint64_t b = base % modulus;

    // 先頭の 1 バイトを窓から抜くときの係数 b^(m-1) mod modulus
    std::uint64_t lead = 1 % modulus;
    for (std::size_t i = 1; i < m; ++i) {
        lead = lead * b % modulus;
    }

    // pattern 全体のハッシュと、先頭の窓のハッシュを求める
    std::uint64_t pattern_hash = 0;
    std::uint64_t window_hash = 0;
    for (std::size_t i = 0; i < m; ++i) {
        pattern_hash = (pattern_hash * b + byte_value(pattern[i])) % modulus;
        window_hash = (window_hash * b + byte_value(text[i])) % modulus;
    }

    for (std::size_t pos = 0;; ++pos) {
        // ハッシュが一致した時だけ直接比較し、偽の一致を除く
        if (window_hash == pattern_hash && text.compare(pos, m, pattern) == 0) {
            hits.push_back(pos);
            if (first_only) {
                break;
            }
        }
        // 窓の末尾が文字列の終わりに達したら終了する
        if (pos + m >= n) {
            break;
        }
        // 先頭の 1 バイトを抜き、末尾へ次のバイトを足す
        const std::uint64_t out = byte_value(text[pos]) % modulus * lead % modulus;
        window_hash = (window_hash + modulus - out) % modulus;
        window_hash = (window_hash * b + byte_value(text[pos + m])) % modulus;
    }
    return hits;
}

}  // namespace detail

/*
{
  "責務": { "find_all": "text の中で pattern が一致する全ての開始位置を返す" },
  "処理": [
    "既定の法と基数で rolling_search を呼ぶ",
    "一致した全ての位置を昇順の列にして返す"
  ],
  "引数": {
    "text": "検索対象の UTF-8 文字列",
    "pattern": "探す文字列。空であってはならない"
  },
  "戻り値": { "positions": "一致した開始位置（バイト単位）の列。一致が無ければ空" },
  "エラー": {
    "std::invalid_argument": "pattern が空の時"
  },
  "補足": [
    "重なる一致も全て含める（例: \"aaaa\" の \"aa\" は 0, 1, 2）",
    "位置は UTF-8 のバイト単位。文字数ではない",
    "text と pattern は呼び出し中のみ参照し、所有しない"
  ]
}
*/
inline std::vector<std::size_t> find_all(std::string_view text, std::string_view pattern) {
    return detail::rolling_search(text, pattern, detail::kDefaultModulus,
                                  detail::kDefaultBase, false);
}

/*
{
  "責務": { "find_first": "text の中で pattern が最初に一致する開始位置を返す" },
  "処理": [
    "既定の法と基数で rolling_search を最初の一致で止める",
    "一致があればその位置を、無ければ空を返す"
  ],
  "引数": {
    "text": "検索対象の UTF-8 文字列",
    "pattern": "探す文字列。空であってはならない"
  },
  "戻り値": { "position": "最初の一致の開始位置（バイト単位）。一致が無ければ std::nullopt" },
  "エラー": {
    "std::invalid_argument": "pattern が空の時"
  },
  "補足": ["位置は UTF-8 のバイト単位。文字数ではない"]
}
*/
inline std::optional<std::size_t> find_first(std::string_view text, std::string_view pattern) {
    const std::vector<std::size_t> hits = detail::rolling_search(
        text, pattern, detail::kDefaultModulus, detail::kDefaultBase, true);
    if (hits.empty()) {
        return std::nullopt;
    }
    return hits.front();
}

}  // namespace jp_rabin_karp
