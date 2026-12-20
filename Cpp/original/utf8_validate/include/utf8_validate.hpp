#pragma once

#include <cstddef>
#include <string_view>

namespace utf8_validate {

namespace detail {

/*
{
  "責務": { "sequence_length": "先頭バイトから、その文字のバイト数を求める" },
  "処理": [
    "0x00〜0x7F なら 1 バイト",
    "0xC2〜0xDF なら 2 バイト（0xC0 と 0xC1 は過長表現になるため使わない）",
    "0xE0〜0xEF なら 3 バイト",
    "0xF0〜0xF4 なら 4 バイト",
    "それ以外（続きのバイト、0xC0、0xC1、0xF5 以上）は先頭として使えないため 0 を返す"
  ],
  "引数": { "lead": "文字の先頭バイト" },
  "戻り値": { "length": "1〜4 のバイト数。先頭として使えない値なら 0" },
  "エラー": {},
  "補足": ["この関数は先頭バイトだけを見る。続きのバイトの範囲は continuation_ok で検査する"]
}
*/
inline std::size_t sequence_length(unsigned char lead) noexcept {
    // ASCII（1 バイト文字）
    if (lead <= 0x7F) {
        return 1;
    }
    // 2 バイト文字（0xC0・0xC1 は過長表現になるので除外）
    if (lead >= 0xC2 && lead <= 0xDF) {
        return 2;
    }
    // 3 バイト文字
    if (lead >= 0xE0 && lead <= 0xEF) {
        return 3;
    }
    // 4 バイト文字（0xF5 以上は U+10FFFF を超えるので除外）
    if (lead >= 0xF0 && lead <= 0xF4) {
        return 4;
    }
    return 0;
}

/*
{
  "責務": { "continuation_ok": "文字の中の 1 つのバイトが、その位置で許される範囲にあるかを判定する" },
  "処理": [
    "既定の範囲 0x80〜0xBF を用意する",
    "先頭からの位置が 1（2 バイト目）の時だけ、先頭バイトに応じて範囲を狭める",
    "判定するバイトが範囲内なら true を返す"
  ],
  "引数": {
    "lead": "その文字の先頭バイト",
    "offset": "先頭からの位置（1 が 2 バイト目）",
    "byte": "判定するバイト"
  },
  "戻り値": { "ok": "範囲内なら true、範囲外なら false" },
  "エラー": {},
  "補足": [
    "0xE0 の次は 0xA0〜0xBF（過長表現を防ぐ）",
    "0xED の次は 0x80〜0x9F（サロゲートを防ぐ）",
    "0xF0 の次は 0x90〜0xBF（過長表現を防ぐ）",
    "0xF4 の次は 0x80〜0x8F（U+10FFFF を超えるのを防ぐ）"
  ]
}
*/
inline bool continuation_ok(unsigned char lead, std::size_t offset, unsigned char byte) noexcept {
    // 既定の続きのバイトの範囲
    unsigned char low = 0x80;
    unsigned char high = 0xBF;

    // 2 バイト目だけ、先頭バイトに応じて範囲を狭める
    if (offset == 1) {
        if (lead == 0xE0) {
            low = 0xA0;
        } else if (lead == 0xED) {
            high = 0x9F;
        } else if (lead == 0xF0) {
            low = 0x90;
        } else if (lead == 0xF4) {
            high = 0x8F;
        }
    }
    return byte >= low && byte <= high;
}

}  // namespace detail

/*
{
  "責務": { "first_error_offset": "バイト列を先頭から検査し、最初に不正な文字の先頭バイトの位置を返す" },
  "処理": [
    "先頭から 1 文字ずつ見る",
    "先頭バイトから文字のバイト数を求め、使えない先頭なら、その位置を返す",
    "残りのバイト数が足りなければ（途中で切れている）、その位置を返す",
    "続きのバイトを continuation_ok で 1 つずつ検査し、範囲外なら、その文字の先頭の位置を返す",
    "すべて正しければ std::string_view::npos を返す"
  ],
  "引数": { "bytes": "検査するバイト列（空でもよい）" },
  "戻り値": { "offset": "最初に不正な文字の先頭バイトの位置。正しければ std::string_view::npos" },
  "エラー": {
    "不正な文字": "過長表現・サロゲート・U+10FFFF を超える値・途中で切れた列・単独の 0x80〜0xFF などは不正として位置を返す"
  },
  "補足": [
    "空の列は正しい UTF-8 なので npos を返す",
    "位置はバイト単位。文字数ではない",
    "文字数や表示幅は utf8_text が扱う。この関数は検査だけを行う"
  ]
}
*/
inline std::size_t first_error_offset(std::string_view bytes) {
    // 次に調べる文字の先頭位置
    std::size_t pos = 0;
    while (pos < bytes.size()) {
        const unsigned char lead = static_cast<unsigned char>(bytes[pos]);
        // 先頭バイトから文字のバイト数を求める
        const std::size_t length = detail::sequence_length(lead);
        if (length == 0) {
            return pos;
        }
        // 残りのバイトが足りなければ途中で切れている
        if (bytes.size() - pos < length) {
            return pos;
        }
        // 続きのバイトを 1 つずつ検査する
        for (std::size_t offset = 1; offset < length; ++offset) {
            const unsigned char byte = static_cast<unsigned char>(bytes[pos + offset]);
            if (!detail::continuation_ok(lead, offset, byte)) {
                return pos;
            }
        }
        // 次の文字へ進む
        pos += length;
    }
    return std::string_view::npos;
}

/*
{
  "責務": { "is_valid_utf8": "バイト列が正しい UTF-8 かどうかを判定する" },
  "処理": ["first_error_offset を呼ぶ", "不正な位置が無ければ true を返す"],
  "引数": { "bytes": "検査するバイト列（空でもよい）" },
  "戻り値": { "valid": "正しい UTF-8 なら true。空の列も true" },
  "エラー": {},
  "補足": ["例外を投げない（noexcept）", "不正な位置が必要な時は first_error_offset を使う"]
}
*/
inline bool is_valid_utf8(std::string_view bytes) noexcept {
    // 不正な位置が 1 つも見つからなければ正しい
    return first_error_offset(bytes) == std::string_view::npos;
}

}  // namespace utf8_validate
