#pragma once

#include <cstddef>
#include <string>
#include <string_view>

namespace jp_truncate {

namespace detail {

/*
{
  "責務": { "decoded_char": "UTF-8 の 1 コードポイント分の復号結果を保持する" },
  "フィールド": {
    "cp": "復号したコードポイント（不正な先頭バイトは、そのバイト値）",
    "length": "そのコードポイントが使ったバイト数（1 以上）"
  },
  "補足": ["length は必ず 1 以上なので、呼び出し側は必ず位置を進められる"]
}
*/
struct decoded_char {
    char32_t cp;
    std::size_t length;
};

/*
{
  "責務": { "is_wide": "コードポイントが全角（表示幅 2）かどうかを簡易表で判定する" },
  "処理": [
    "U+303F は全角の範囲から除外する",
    "簡易表の範囲のどれかに入るかを判定する"
  ],
  "引数": {
    "cp": "判定するコードポイント"
  },
  "戻り値": { "is_wide": "全角なら true、それ以外は false" },
  "エラー": {},
  "補足": [
    "簡易表: U+1100〜U+115F、U+2E80〜U+A4CF（U+303F を除く）、U+AC00〜U+D7A3、U+F900〜U+FAFF、U+FE30〜U+FE4F、U+FF00〜U+FF60、U+FFE0〜U+FFE6、U+20000〜U+3FFFD",
    "簡易表に無い文字は全て幅 1 とする"
  ]
}
*/
inline bool is_wide(char32_t cp) noexcept {
    // U+303F は範囲に入るが、幅 1 として扱う
    if (cp == 0x303F) {
        return false;
    }
    return (cp >= 0x1100 && cp <= 0x115F) ||
           (cp >= 0x2E80 && cp <= 0xA4CF) ||
           (cp >= 0xAC00 && cp <= 0xD7A3) ||
           (cp >= 0xF900 && cp <= 0xFAFF) ||
           (cp >= 0xFE30 && cp <= 0xFE4F) ||
           (cp >= 0xFF00 && cp <= 0xFF60) ||
           (cp >= 0xFFE0 && cp <= 0xFFE6) ||
           (cp >= 0x20000 && cp <= 0x3FFFD);
}

/*
{
  "責務": { "decode_at": "指定位置から UTF-8 の 1 コードポイントを取り出す" },
  "処理": [
    "先頭バイトで必要な続きバイト数を決める",
    "先頭バイトが不正、または続きバイトが足りない場合は 1 バイトとして返す",
    "続きバイトが 10xxxxxx の形かを確かめ、違えば 1 バイトとして返す",
    "続きバイトの下位 6 ビットを連結してコードポイントを作る"
  ],
  "引数": {
    "text": "UTF-8 の文字列",
    "pos": "取り出す位置（text.size() より小さいこと）"
  },
  "戻り値": { "decoded_char": "取り出したコードポイントと使ったバイト数" },
  "エラー": {},
  "補足": [
    "不正な UTF-8 の検査は行わない（utf8_validate の役割）",
    "範囲外のバイトは読まない。無限ループにならないよう length は必ず 1 以上を返す"
  ]
}
*/
inline decoded_char decode_at(std::string_view text, std::size_t pos) noexcept {
    const unsigned char lead = static_cast<unsigned char>(text[pos]);
    // ASCII は 1 バイトでそのまま返す
    if (lead < 0x80) {
        return decoded_char{static_cast<char32_t>(lead), 1};
    }

    // 先頭バイトから続きバイト数と、先頭バイト側の値を決める
    std::size_t need = 0;
    char32_t cp = 0;
    if (lead >= 0xC0 && lead <= 0xDF) {
        need = 1;
        cp = lead & 0x1F;
    } else if (lead >= 0xE0 && lead <= 0xEF) {
        need = 2;
        cp = lead & 0x0F;
    } else if (lead >= 0xF0 && lead <= 0xF7) {
        need = 3;
        cp = lead & 0x07;
    } else {
        // 続きバイトとして使えない先頭バイトは 1 バイトとして扱う
        return decoded_char{static_cast<char32_t>(lead), 1};
    }

    // 続きバイトが文字列の終わりを超える場合は 1 バイトとして扱う
    if (text.size() - pos <= need) {
        return decoded_char{static_cast<char32_t>(lead), 1};
    }

    // 続きバイトを 1 つずつ確かめて連結する
    for (std::size_t i = 1; i <= need; ++i) {
        const unsigned char next = static_cast<unsigned char>(text[pos + i]);
        if ((next & 0xC0) != 0x80) {
            return decoded_char{static_cast<char32_t>(lead), 1};
        }
        cp = (cp << 6) | static_cast<char32_t>(next & 0x3F);
    }
    return decoded_char{cp, need + 1};
}

/*
{
  "責務": { "text_width": "UTF-8 文字列の表示幅を求める（全角 2、それ以外 1）" },
  "処理": [
    "先頭から 1 コードポイントずつ decode_at で取り出す",
    "全角なら 2、それ以外は 1 を加える",
    "取り出したバイト数だけ位置を進める"
  ],
  "引数": {
    "text": "表示幅を求める UTF-8 文字列"
  },
  "戻り値": { "width": "表示幅の合計。空文字なら 0" },
  "エラー": {},
  "補足": ["不正な UTF-8 も 1 バイトずつ幅 1 として数える"]
}
*/
inline std::size_t text_width(std::string_view text) noexcept {
    std::size_t width = 0;
    std::size_t pos = 0;
    while (pos < text.size()) {
        const decoded_char decoded = decode_at(text, pos);
        // 全角は 2、それ以外は 1 として加算する
        width += is_wide(decoded.cp) ? 2 : 1;
        pos += decoded.length;
    }
    return width;
}

}  // namespace detail

/*
{
  "責務": { "truncate_width": "表示幅が max_width 以下になるように UTF-8 文字列を切り詰め、収まらない時だけ省略記号を付ける" },
  "処理": [
    "text の表示幅が max_width 以下ならそのまま返す",
    "省略記号の表示幅を求め、max_width を超えるなら省略記号を空にする",
    "max_width から省略記号の幅を引いた予算を求める",
    "先頭から 1 コードポイントずつ、予算を超えない範囲で取り込む",
    "取り込んだ部分の後ろに省略記号を付けて返す"
  ],
  "引数": {
    "text": "切り詰める UTF-8 文字列",
    "max_width": "表示幅の上限（半角 1、全角 2 で数える）",
    "ellipsis": "切り詰めた時に末尾へ付ける省略記号（UTF-8）"
  },
  "戻り値": { "result": "表示幅が max_width 以下の UTF-8 文字列。収まる時は text と同じ内容" },
  "エラー": {},
  "補足": [
    "文字の途中では切らず、コードポイントの境目で切る",
    "省略記号も表示幅に含める。省略記号の幅が max_width を超える時は、省略記号を付けずに切る",
    "空文字は空文字を返す",
    "不正な UTF-8 は検査しない。範囲外を読まず、無限ループしない",
    "文字数の数え方は utf8_text の役割で、この関数では扱わない"
  ]
}
*/
inline std::string truncate_width(std::string_view text, std::size_t max_width, std::string_view ellipsis) {
    // 全体が収まるならそのまま返す
    if (detail::text_width(text) <= max_width) {
        return std::string(text);
    }

    // 省略記号が入らない時は、省略記号を空にして切る
    std::string_view tail = ellipsis;
    std::size_t ellipsis_width = detail::text_width(ellipsis);
    if (ellipsis_width > max_width) {
        tail = std::string_view();
        ellipsis_width = 0;
    }

    // 本文に使える表示幅（省略記号の分を除く）
    const std::size_t budget = max_width - ellipsis_width;

    // 予算を超えない範囲で、コードポイントの境目まで進める
    std::size_t width = 0;
    std::size_t pos = 0;
    while (pos < text.size()) {
        const detail::decoded_char decoded = detail::decode_at(text, pos);
        const std::size_t cell = detail::is_wide(decoded.cp) ? 2 : 1;
        // 次の文字を入れると予算を超える時は、ここで止める（引き算で溢れを防ぐ）
        if (cell > budget - width) {
            break;
        }
        width += cell;
        pos += decoded.length;
    }

    // 残した本文の後ろに省略記号を付ける
    std::string result(text.substr(0, pos));
    result.append(tail.data(), tail.size());
    return result;
}

}  // namespace jp_truncate
