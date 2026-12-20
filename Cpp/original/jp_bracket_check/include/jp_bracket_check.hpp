#pragma once

#include <cstddef>
#include <string_view>
#include <vector>

namespace jp_bracket_check {

namespace detail {

/*
{
  "責務": { "decode_utf8_at": "指定位置から UTF-8 の 1 文字を読み、コードポイントと長さを返す" },
  "処理": [
    "先頭バイトから必要なバイト数を決める",
    "残りのバイト数が足りなければ不正とする",
    "続きのバイトが許される範囲か確かめ、コードポイントを組み立てる",
    "不正なら長さ 0 を返す"
  ],
  "引数": {
    "text": "UTF-8 の文字列",
    "pos": "読み始める位置（バイト）。text.size() 未満であること"
  },
  "戻り値": {
    "length": "読んだ文字のバイト数（1 から 4）。不正な UTF-8 なら 0",
    "code_point": "読めた場合のコードポイント（出力引数）。不正な場合は使わない"
  },
  "エラー": { "不正な UTF-8": "長さ 0 を返す。例外は投げない" },
  "補足": [
    "text の範囲外は読まない（残りのバイト数で境界を確かめる）",
    "過長表現・サロゲート・U+10FFFF 超えは不正として扱う"
  ]
}
*/
inline std::size_t decode_utf8_at(std::string_view text, std::size_t pos, char32_t& code_point) noexcept {
    // 先頭バイト
    const auto lead = static_cast<unsigned char>(text[pos]);
    if (lead < 0x80) {
        code_point = lead;
        return 1;
    }

    // 必要なバイト数と、2 バイト目が取りうる範囲、先頭バイトから取り出す値
    std::size_t length = 0;
    unsigned char second_lo = 0x80;
    unsigned char second_hi = 0xBF;
    char32_t value = 0;
    if (lead >= 0xC2 && lead <= 0xDF) {
        length = 2;
        value = lead & 0x1F;
    } else if (lead >= 0xE0 && lead <= 0xEF) {
        length = 3;
        value = lead & 0x0F;
        // 過長表現とサロゲートを除く
        if (lead == 0xE0) {
            second_lo = 0xA0;
        }
        if (lead == 0xED) {
            second_hi = 0x9F;
        }
    } else if (lead >= 0xF0 && lead <= 0xF4) {
        length = 4;
        value = lead & 0x07;
        // 過長表現と U+10FFFF 超えを除く
        if (lead == 0xF0) {
            second_lo = 0x90;
        }
        if (lead == 0xF4) {
            second_hi = 0x8F;
        }
    } else {
        // 続きバイトだけ、または使われない先頭バイト
        return 0;
    }

    // 残りのバイト数が足りなければ、範囲外を読まないように不正とする
    if (text.size() - pos < length) {
        return 0;
    }

    // 続きのバイトを順に確かめ、コードポイントを組み立てる
    for (std::size_t k = 1; k < length; ++k) {
        const auto byte = static_cast<unsigned char>(text[pos + k]);
        const unsigned char lo = (k == 1) ? second_lo : 0x80;
        const unsigned char hi = (k == 1) ? second_hi : 0xBF;
        if (byte < lo || byte > hi) {
            return 0;
        }
        value = (value << 6) | (byte & 0x3F);
    }

    code_point = value;
    return length;
}

/*
{
  "責務": { "bracket_group": "コードポイントが対象の括弧なら、組の番号と開き括弧か閉じ括弧かを返す" },
  "処理": [
    "6 組の開き括弧と閉じ括弧の表を順に見る",
    "一致すれば組の番号と開き・閉じの区別を出力引数へ入れ、true を返す",
    "どれにも一致しなければ false を返す"
  ],
  "引数": {
    "code_point": "調べる文字のコードポイント",
    "group": "組の番号（0 から 5）を入れる出力引数。一致しない時は変更しない",
    "is_open": "開き括弧なら true、閉じ括弧なら false を入れる出力引数。一致しない時は変更しない"
  },
  "戻り値": { "is_bracket": "対象の括弧なら true、そうでなければ false" },
  "エラー": {},
  "補足": [
    "対象は（）「」『』［］〔〕【】の 12 文字（6 組）",
    "ASCII の括弧は対象にしない"
  ]
}
*/
inline bool bracket_group(char32_t code_point, std::size_t& group, bool& is_open) noexcept {
    // 組の表（開き括弧, 閉じ括弧）
    struct bracket_pair {
        char32_t open;
        char32_t close;
    };
    constexpr bracket_pair pairs[] = {
        {0xFF08, 0xFF09},  // （）
        {0x300C, 0x300D},  // 「」
        {0x300E, 0x300F},  // 『』
        {0xFF3B, 0xFF3D},  // ［］
        {0x3014, 0x3015},  // 〔〕
        {0x3010, 0x3011},  // 【】
    };

    for (std::size_t i = 0; i < sizeof(pairs) / sizeof(pairs[0]); ++i) {
        if (code_point == pairs[i].open) {
            group = i;
            is_open = true;
            return true;
        }
        if (code_point == pairs[i].close) {
            group = i;
            is_open = false;
            return true;
        }
    }
    return false;
}

/*
{
  "責務": { "scan_unbalanced": "括弧の対応を先頭から検査し、最初に対応しない括弧の位置を返す" },
  "処理": [
    "先頭から UTF-8 の 1 文字ずつ読む",
    "不正な UTF-8 は括弧として扱わず、1 バイト進める",
    "開き括弧は組の番号と位置をスタックに積む",
    "閉じ括弧はスタックが空、または最も内側の開き括弧と組が違えば、その位置を返す",
    "一致すればスタックから取り除く",
    "末尾まで見て、スタックに残った最も内側の開き括弧の位置を返す。残りが無ければ npos"
  ],
  "引数": {
    "text": "検査する UTF-8 の文字列"
  },
  "戻り値": {
    "offset": "最初に対応しない括弧の先頭バイト位置。正しければ std::string_view::npos"
  },
  "エラー": { "std::bad_alloc": "スタックの確保に失敗した時に投げられる" },
  "補足": [
    "最初に問題が見つかった位置を優先する",
    "組が違う閉じ括弧は、その閉じ括弧の位置を返す",
    "未了の開き括弧は、末尾で残った最も内側のものの位置を返す"
  ]
}
*/
inline std::size_t scan_unbalanced(std::string_view text) {
    // 開き括弧の組の番号と位置を積むスタック
    struct open_entry {
        std::size_t group;
        std::size_t offset;
    };
    std::vector<open_entry> stack;

    std::size_t pos = 0;
    while (pos < text.size()) {
        char32_t code_point = 0;
        const std::size_t length = decode_utf8_at(text, pos, code_point);
        // 不正な UTF-8 は括弧として扱わず、1 バイトだけ進める
        if (length == 0) {
            ++pos;
            continue;
        }

        std::size_t group = 0;
        bool is_open = false;
        if (bracket_group(code_point, group, is_open)) {
            if (is_open) {
                stack.push_back(open_entry{group, pos});
            } else {
                // 対応する開き括弧が無い、または組が違う閉じ括弧
                if (stack.empty() || stack.back().group != group) {
                    return pos;
                }
                stack.pop_back();
            }
        }
        pos += length;
    }

    // 残った開き括弧のうち最も内側のもの
    if (stack.empty()) {
        return std::string_view::npos;
    }
    return stack.back().offset;
}

}  // namespace detail

/*
{
  "責務": { "is_balanced": "文字列の括弧が正しく対応しているかを返す" },
  "処理": ["detail::scan_unbalanced で最初に対応しない括弧を探す", "見つからなければ true を返す"],
  "引数": {
    "text": "検査する UTF-8 の文字列（空文字も可）"
  },
  "戻り値": {
    "balanced": "括弧が正しく対応していれば true。括弧が無い文字列と空文字も true"
  },
  "エラー": { "std::bad_alloc": "内部のスタック確保に失敗した時に投げられる" },
  "補足": [
    "内部でメモリを確保するため noexcept は付けない",
    "対象は（）「」『』［］〔〕【】の 12 文字（6 組）。ASCII の括弧は対象外"
  ]
}
*/
inline bool is_balanced(std::string_view text) {
    // 対応しない括弧が見つからなければ正しい
    return detail::scan_unbalanced(text) == std::string_view::npos;
}

/*
{
  "責務": { "first_unbalanced_offset": "最初に対応しない括弧の先頭バイト位置を返す" },
  "処理": ["detail::scan_unbalanced に検査を任せる", "結果の位置をそのまま返す"],
  "引数": {
    "text": "検査する UTF-8 の文字列"
  },
  "戻り値": {
    "offset": "最初に対応しない括弧の先頭バイト位置。正しければ std::string_view::npos"
  },
  "エラー": { "std::bad_alloc": "内部のスタック確保に失敗した時に投げられる" },
  "補足": [
    "閉じていない開き括弧は、末尾で残った最も内側のものの位置を返す",
    "組が違う閉じ括弧、対応する開き括弧が無い閉じ括弧は、その閉じ括弧の位置を返す"
  ]
}
*/
inline std::size_t first_unbalanced_offset(std::string_view text) {
    return detail::scan_unbalanced(text);
}

}  // namespace jp_bracket_check
