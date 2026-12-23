#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace shift_and {

/*
{
  "責務": { "kMaxPatternLength": "パターンの長さ（コードポイント数）の上限を表す" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": [],
  "エラー": {},
  "補足": ["状態を 64 ビットの整数 1 個で持つため、上限は 64 である"]
}
*/
constexpr std::size_t kMaxPatternLength = 64;

namespace detail {

/*
{
  "責務": { "decode_utf8": "UTF-8 の文字列を、コードポイントの列へ厳密に変換する" },
  "処理": [
    "先頭バイトから、続くバイト数（1〜4）を決める",
    "続くバイトが 10xxxxxx の形か確かめ、コードポイントを組み立てる",
    "過長形式・サロゲート・0x10FFFF を超える値は不正として弾く"
  ],
  "引数": {
    "s": "変換する UTF-8 のバイト列"
  },
  "戻り値": "コードポイントの列。空の入力なら空の列",
  "副作用": [],
  "エラー": {
    "std::invalid_argument": "不正な UTF-8 のとき（途中で切れた列を含む）"
  },
  "補足": ["出力の領域は、この関数の中で標準の vector として確保する"]
}
*/
inline std::vector<std::uint32_t> decode_utf8(std::string_view s) {
  std::vector<std::uint32_t> out;
  out.reserve(s.size());
  std::size_t i = 0;
  const std::size_t n = s.size();
  while (i < n) {
    const auto c0 = static_cast<std::uint8_t>(s[i]);
    std::size_t len = 0;
    std::uint32_t cp = 0;
    if (c0 < 0x80U) {
      len = 1;
      cp = c0;
    } else if (c0 >= 0xC2U && c0 <= 0xDFU) {
      len = 2;
      cp = c0 & 0x1FU;
    } else if (c0 >= 0xE0U && c0 <= 0xEFU) {
      len = 3;
      cp = c0 & 0x0FU;
    } else if (c0 >= 0xF0U && c0 <= 0xF4U) {
      len = 4;
      cp = c0 & 0x07U;
    } else {
      throw std::invalid_argument("shift_and: invalid UTF-8 lead byte");
    }
    if (i + len > n) {
      throw std::invalid_argument("shift_and: truncated UTF-8 sequence");
    }
    // 続くバイトは 10xxxxxx の形でなければならない
    for (std::size_t k = 1; k < len; ++k) {
      const auto cc = static_cast<std::uint8_t>(s[i + k]);
      if ((cc & 0xC0U) != 0x80U) {
        throw std::invalid_argument("shift_and: invalid UTF-8 continuation byte");
      }
      cp = (cp << 6U) | (cc & 0x3FU);
    }
    // 過長形式・サロゲート・範囲外を弾く
    if (len == 3 && (cp < 0x800U || (cp >= 0xD800U && cp <= 0xDFFFU))) {
      throw std::invalid_argument("shift_and: invalid UTF-8 code point");
    }
    if (len == 4 && (cp < 0x10000U || cp > 0x10FFFFU)) {
      throw std::invalid_argument("shift_and: invalid UTF-8 code point");
    }
    out.push_back(cp);
    i += len;
  }
  return out;
}

/*
{
  "責務": { "scan": "Shift-And 法で、パターンの一致する開始位置を求める共通処理" },
  "処理": [
    "パターンと本文を、コードポイントの列へ変換して検査する",
    "パターンの各文字について、出現位置のビットマスクを作る",
    "本文を 1 文字ずつ読み、状態 D を D = ((D << 1) | 1) & B[文字] で更新する",
    "最上位ビットが立ったら、その位置で一致が終わったと判定し、開始位置を記録する",
    "first_only が真なら、最初の一致で打ち切る"
  ],
  "引数": {
    "text": "検索される UTF-8 の本文",
    "first_only": "真なら最初の一致だけを求める",
    "pattern": "探す UTF-8 のパターン"
  },
  "戻り値": "一致した開始位置（コードポイント単位）の列。昇順",
  "副作用": [],
  "エラー": {
    "std::invalid_argument": "パターンが空か 64 コードポイントを超えるとき、または入力が不正な UTF-8 のとき"
  },
  "補足": ["計算量は本文の長さに比例し、状態の更新は 1 文字につき定数回の整数演算である"]
}
*/
inline std::vector<std::size_t> scan(std::string_view text,
                                     bool first_only,
                                     std::string_view pattern) {
  const std::vector<std::uint32_t> p = decode_utf8(pattern);
  if (p.empty() || p.size() > kMaxPatternLength) {
    throw std::invalid_argument("shift_and: pattern must be 1 to 64 code points");
  }
  const std::vector<std::uint32_t> t = decode_utf8(text);
  const std::size_t m = p.size();

  // 各文字が、パターンのどの位置（ビット）に現れるかを表すマスク
  std::unordered_map<std::uint32_t, std::uint64_t> masks;
  for (std::size_t i = 0; i < m; ++i) {
    masks[p[i]] |= std::uint64_t{1} << i;
  }

  // 状態のビット m-1 が立つと、パターン全体が一致したことを表す
  const std::uint64_t accept = std::uint64_t{1} << (m - 1);
  std::uint64_t state = 0;
  std::vector<std::size_t> result;
  for (std::size_t j = 0; j < t.size(); ++j) {
    const auto it = masks.find(t[j]);
    const std::uint64_t mask = (it == masks.end()) ? 0 : it->second;
    state = ((state << 1) | 1U) & mask;
    if ((state & accept) != 0) {
      // 一致が j で終わるので、開始位置は j + 1 - m である
      result.push_back(j + 1 - m);
      if (first_only) {
        break;
      }
    }
  }
  return result;
}

}  // namespace detail

/*
{
  "責務": { "find_all": "本文の中で、パターンと一致するすべての開始位置を求める" },
  "処理": [
    "パターンと本文を検査し、Shift-And 法で全部の一致を走査する",
    "一致の開始位置を、コードポイント単位で昇順に集める"
  ],
  "引数": {
    "text": "検索される UTF-8 の本文。空でもよい",
    "pattern": "探す UTF-8 のパターン。1 〜 64 コードポイント"
  },
  "戻り値": "一致する開始位置（コードポイント単位）の列。一致がなければ空",
  "副作用": [],
  "エラー": {
    "std::invalid_argument": "パターンが空か 64 コードポイントを超えるとき、または不正な UTF-8 のとき"
  },
  "補足": ["重なる一致も数える（例: \"aa\" の中の \"a\" は位置 0 と 1）", "位置はバイトではなくコードポイント単位である"]
}
*/
inline std::vector<std::size_t> find_all(std::string_view text,
                                         std::string_view pattern) {
  return detail::scan(text, false, pattern);
}

/*
{
  "責務": { "find_first": "本文の中で、パターンが最初に一致する開始位置を求める" },
  "処理": [
    "パターンと本文を検査し、Shift-And 法で走査する",
    "最初の一致が見つかった時点で走査を打ち切る"
  ],
  "引数": {
    "text": "検索される UTF-8 の本文。空でもよい",
    "pattern": "探す UTF-8 のパターン。1 〜 64 コードポイント"
  },
  "戻り値": "最初の一致の開始位置（コードポイント単位）。一致がなければ std::nullopt",
  "副作用": [],
  "エラー": {
    "std::invalid_argument": "パターンが空か 64 コードポイントを超えるとき、または不正な UTF-8 のとき"
  },
  "補足": ["位置はバイトではなくコードポイント単位である"]
}
*/
inline std::optional<std::size_t> find_first(std::string_view text,
                                             std::string_view pattern) {
  const std::vector<std::size_t> hits = detail::scan(text, true, pattern);
  if (hits.empty()) {
    return std::nullopt;
  }
  return hits.front();
}

}  // namespace shift_and
