#pragma once

#include <cstddef>
#include <string_view>

namespace jp_eaw_width {

namespace detail {

/*
{
  "責務": { "decoded_char": "UTF-8 の 1 コードポイント分の復号結果を保持する" },
  "フィールド": {
    "cp": "復号したコードポイント（valid が false のときは 0）",
    "length": "そのコードポイントが使ったバイト数（1 以上）",
    "valid": "正しい UTF-8 として復号できたかどうか"
  },
  "補足": ["length は必ず 1 以上なので、呼び出し側は必ず位置を進められる"]
}
*/
struct decoded_char {
    char32_t cp;
    std::size_t length;
    bool valid;
};

/*
{
  "責務": { "decode_utf8_at": "指定位置から UTF-8 の 1 文字を復号する" },
  "処理": [
    "先頭バイトから必要な続きバイト数を決める",
    "続きバイトが足りない、または続きバイトの形式が違えば不正として 1 バイト進める",
    "過剰な長さの符号化、サロゲート、0x10FFFF を超える値は不正とする"
  ],
  "引数": {
    "text": "復号する UTF-8 文字列",
    "pos": "復号を始めるバイト位置（text.size() 未満であること）"
  },
  "戻り値": { "decoded_char": "復号結果。不正な場合は valid が false で length は 1" },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
inline decoded_char decode_utf8_at(std::string_view text, std::size_t pos) noexcept {
    const unsigned char lead = static_cast<unsigned char>(text[pos]);

    // ASCII は 1 バイトでそのまま復号する
    if (lead < 0x80) {
        return decoded_char{static_cast<char32_t>(lead), 1, true};
    }

    // 先頭バイトから、続きバイト数と初期値、最小値（過剰な長さの符号化を防ぐため）を決める
    std::size_t extra = 0;
    char32_t cp = 0;
    char32_t min_cp = 0;
    if (lead >= 0xC2 && lead <= 0xDF) {
        extra = 1;
        cp = lead & 0x1F;
        min_cp = 0x80;
    } else if (lead >= 0xE0 && lead <= 0xEF) {
        extra = 2;
        cp = lead & 0x0F;
        min_cp = 0x800;
    } else if (lead >= 0xF0 && lead <= 0xF4) {
        extra = 3;
        cp = lead & 0x07;
        min_cp = 0x10000;
    } else {
        // 続きバイトだけ、または使われない先頭バイトは不正
        return decoded_char{0, 1, false};
    }

    // 続きバイトが足りなければ不正として 1 バイトだけ進める
    if (pos + extra >= text.size()) {
        return decoded_char{0, 1, false};
    }

    // 続きバイトを順に取り込み、形式（10xxxxxx）を確かめる
    for (std::size_t i = 1; i <= extra; ++i) {
        const unsigned char b = static_cast<unsigned char>(text[pos + i]);
        if ((b & 0xC0) != 0x80) {
            return decoded_char{0, 1, false};
        }
        cp = (cp << 6) | (b & 0x3F);
    }

    // 過剰な長さの符号化、サロゲート、Unicode の上限超えは不正とする
    if (cp < min_cp || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
        return decoded_char{0, 1, false};
    }

    return decoded_char{cp, extra + 1, true};
}

}  // namespace detail

/*
{
  "責務": { "char_width": "1 つのコードポイントの表示幅（0・1・2）を返す" },
  "処理": [
    "0x10FFFF を超える値は幅 1 とする",
    "結合文字とゼロ幅の文字は幅 0 とする",
    "全角の範囲に入る文字は幅 2 とする",
    "曖昧幅の範囲に入る文字は、ambiguous_wide が true なら幅 2、false なら幅 1 とする",
    "それ以外は幅 1 とする"
  ],
  "引数": {
    "cp": "表示幅を調べるコードポイント（char32_t）",
    "ambiguous_wide": "曖昧幅の文字を全角（幅 2）として扱うかどうか"
  },
  "戻り値": { "width": "表示幅（0・1・2 のどれか）" },
  "エラー": {},
  "副作用": [],
  "補足": [
    "幅 0: U+0300〜U+036F（結合文字）、U+200B（ゼロ幅スペース）、U+200D（ZWJ）",
    "幅 2: U+1100〜U+115F、U+2E80〜U+303E、U+3041〜U+33FF（かなを含む）、U+3400〜U+4DBF、U+4E00〜U+9FFF、U+AC00〜U+D7A3、U+F900〜U+FAFF、U+FE30〜U+FE4F、U+FF01〜U+FF60、U+FFE0〜U+FFE6、U+20000〜U+3FFFD",
    "曖昧幅: U+0391〜U+03C9（ギリシャ文字）",
    "主要なブロックだけを扱う。全 Unicode の幅表は対象外",
    "例外は投げない（noexcept）"
  ]
}
*/
inline std::size_t char_width(char32_t cp, bool ambiguous_wide) noexcept {
    // 0x10FFFF を超える不正な値は幅 1 とする
    if (cp > 0x10FFFF) {
        return 1;
    }

    // 結合文字、ゼロ幅スペース、ZWJ は幅 0 とする
    if ((cp >= 0x0300 && cp <= 0x036F) || cp == 0x200B || cp == 0x200D) {
        return 0;
    }

    // 全角（幅 2）の範囲
    if ((cp >= 0x1100 && cp <= 0x115F) ||
        (cp >= 0x2E80 && cp <= 0x303E) ||
        (cp >= 0x3041 && cp <= 0x33FF) ||
        (cp >= 0x3400 && cp <= 0x4DBF) ||
        (cp >= 0x4E00 && cp <= 0x9FFF) ||
        (cp >= 0xAC00 && cp <= 0xD7A3) ||
        (cp >= 0xF900 && cp <= 0xFAFF) ||
        (cp >= 0xFE30 && cp <= 0xFE4F) ||
        (cp >= 0xFF01 && cp <= 0xFF60) ||
        (cp >= 0xFFE0 && cp <= 0xFFE6) ||
        (cp >= 0x20000 && cp <= 0x3FFFD)) {
        return 2;
    }

    // 曖昧幅（ギリシャ文字）は、指定に従って幅 1 か 2 にする
    if (cp >= 0x0391 && cp <= 0x03C9) {
        return ambiguous_wide ? 2 : 1;
    }

    // それ以外は幅 1 とする
    return 1;
}

/*
{
  "責務": { "text_width": "UTF-8 文字列の表示幅の合計を返す" },
  "処理": [
    "先頭から 1 文字ずつ UTF-8 として復号する",
    "正しく復号できた文字は char_width で幅を求めて合計に加える",
    "不正なバイトは幅 1 として数え、1 バイトだけ進める"
  ],
  "引数": {
    "text": "幅を調べる UTF-8 文字列（std::string_view）",
    "ambiguous_wide": "曖昧幅の文字を全角（幅 2）として扱うかどうか"
  },
  "戻り値": { "width": "文字列全体の表示幅の合計（空文字列なら 0）" },
  "エラー": {},
  "副作用": [],
  "補足": [
    "例外は投げない（noexcept）",
    "不正な UTF-8 のバイトは幅 1 として扱う"
  ]
}
*/
inline std::size_t text_width(std::string_view text, bool ambiguous_wide) noexcept {
    std::size_t total = 0;
    std::size_t pos = 0;

    // 文字列の終わりまで 1 文字ずつ進む
    while (pos < text.size()) {
        const detail::decoded_char d = detail::decode_utf8_at(text, pos);
        if (d.valid) {
            total += char_width(d.cp, ambiguous_wide);
        } else {
            // 不正なバイトは幅 1 とする
            total += 1;
        }
        pos += d.length;
    }

    return total;
}

}  // namespace jp_eaw_width
