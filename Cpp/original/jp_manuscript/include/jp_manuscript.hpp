#pragma once

#include <cstddef>
#include <stdexcept>

namespace jp_manuscript {

namespace detail {

/*
{
  "責務": { "ceil_div": "整数の割り算を切り上げて返す（浮動小数点を使わない）" },
  "処理": [
    "商を chars / per で求める",
    "余りを chars % per で求める",
    "余りがあれば商を 1 増やして返す"
  ],
  "引数": {
    "chars": "字数（被除数）",
    "per": "1 単位あたりの字数（除数。0 であってはならない）"
  },
  "戻り値": { "quotient": "切り上げた商" },
  "エラー": {},
  "補足": [
    "(chars + per - 1) は使わない。大きい値でオーバーフローするため、商と余りで判定する",
    "per が 0 の検査は呼び出し側で行う"
  ]
}
*/
inline std::size_t ceil_div(std::size_t chars, std::size_t per) noexcept {
    // 商と余りを求める
    const std::size_t quotient = chars / per;
    const std::size_t remainder = chars % per;
    // 余りがあれば 1 つ多く必要になる
    return remainder != 0 ? quotient + 1 : quotient;
}

}  // namespace detail

/*
{
  "責務": { "sheets_for": "字数から必要な原稿用紙の枚数を求める（端数は切り上げ）" },
  "処理": [
    "per_sheet が 0 なら std::invalid_argument を投げる",
    "chars を per_sheet で割り、余りがあれば切り上げる"
  ],
  "引数": {
    "chars": "原稿の字数",
    "per_sheet": "1 枚あたりの字数（既定は 400）"
  },
  "戻り値": { "sheets": "必要な枚数。0 字なら 0" },
  "エラー": { "std::invalid_argument": "per_sheet が 0 のとき" },
  "補足": ["切り上げは整数の計算で行う", "1 字でも 1 枚と数える"]
}
*/
inline std::size_t sheets_for(std::size_t chars, std::size_t per_sheet = 400) {
    // 0 で割ることを防ぐ
    if (per_sheet == 0) {
        throw std::invalid_argument("jp_manuscript::sheets_for: per_sheet must be greater than 0");
    }
    return detail::ceil_div(chars, per_sheet);
}

/*
{
  "責務": { "lines_for": "1 枚の中で必要な行数を求める（端数は切り上げ）" },
  "処理": [
    "per_line が 0 なら std::invalid_argument を投げる",
    "chars を per_line で割り、余りがあれば切り上げる"
  ],
  "引数": {
    "chars": "1 枚の中の字数",
    "per_line": "1 行あたりの字数（既定は 20）"
  },
  "戻り値": { "lines": "必要な行数。0 字なら 0" },
  "エラー": { "std::invalid_argument": "per_line が 0 のとき" },
  "補足": ["400 字詰めは 20 字 × 20 行", "切り上げは整数の計算で行う"]
}
*/
inline std::size_t lines_for(std::size_t chars, std::size_t per_line = 20) {
    // 0 で割ることを防ぐ
    if (per_line == 0) {
        throw std::invalid_argument("jp_manuscript::lines_for: per_line must be greater than 0");
    }
    return detail::ceil_div(chars, per_line);
}

/*
{
  "責務": { "remainder_for": "最後の 1 枚に書いた字数を求める" },
  "処理": [
    "per_sheet が 0 なら std::invalid_argument を投げる",
    "chars が 0 なら 0 を返す",
    "chars を per_sheet で割った余りを求める",
    "余りが 0 なら per_sheet を返し、そうでなければ余りを返す"
  ],
  "引数": {
    "chars": "原稿の字数",
    "per_sheet": "1 枚あたりの字数（既定は 400）"
  },
  "戻り値": { "remainder": "最後の 1 枚に書いた字数。ちょうど埋まった時は per_sheet、0 字なら 0" },
  "エラー": { "std::invalid_argument": "per_sheet が 0 のとき" },
  "補足": ["400 字は 400、401 字は 1 を返す"]
}
*/
inline std::size_t remainder_for(std::size_t chars, std::size_t per_sheet = 400) {
    // 0 で割ることを防ぐ
    if (per_sheet == 0) {
        throw std::invalid_argument("jp_manuscript::remainder_for: per_sheet must be greater than 0");
    }
    // 0 字なら書いた枚が無いので 0
    if (chars == 0) {
        return 0;
    }
    const std::size_t remainder = chars % per_sheet;
    // ちょうど埋まった時は最後の 1 枚が per_sheet 字になる
    return remainder == 0 ? per_sheet : remainder;
}

}  // namespace jp_manuscript
