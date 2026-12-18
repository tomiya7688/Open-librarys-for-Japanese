#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace olj {
namespace utf8_text {

/*
{
  "責務": { "DecodedChar": "UTF-8 の1文字をデコードした結果（コードポイントと占有バイト数）を保持する" },
  "フィールド": {
    "cp": "デコードしたコードポイント。不正な場合は先頭バイトの値",
    "length": "この文字が占めるバイト数（不正な場合は 1）"
  },
  "補足": [
    "内部実装の詳細であり、利用者が直接使う型ではない"
  ]
}
*/
namespace detail {
struct DecodedChar {
    char32_t cp;
    std::size_t length;
};

/*
{
  "責務": { "decode_at": "文字列の指定位置から1文字を取り出し、UTF-8 として正しいかを判定する" },
  "処理": [
    "先頭バイトで文字の長さ（1〜4）を決める",
    "続きのバイトが 10xxxxxx の形か確かめる",
    "最短の符号化でない・サロゲート・0x10FFFF 超えを不正として弾く",
    "不正なら先頭の1バイトだけを1文字として返す"
  ],
  "引数": {
    "s": "UTF-8 の文字列",
    "pos": "読み始める位置（バイト単位）。s.size() 未満であること"
  },
  "戻り値": { "DecodedChar": "コードポイントと占有バイト数" },
  "エラー": { "不正な UTF-8": "例外は投げず、1バイトを1文字として返す" },
  "補足": [
    "pos が s.size() 以上の場合の動作は未定義（呼び出し側で保証する）"
  ]
}
*/
inline DecodedChar decode_at(std::string_view s, std::size_t pos) {
    // 先頭バイトを取り出す
    const auto lead = static_cast<unsigned char>(s[pos]);

    // 先頭バイトから、後続バイトの数と最短符号化の下限を決める
    std::size_t length = 0;
    std::size_t continuation = 0;
    char32_t cp = 0;
    char32_t min_cp = 0;

    if (lead < 0x80) {
        // ASCII（1バイト）
        return {lead, 1};
    } else if ((lead & 0xE0) == 0xC0) {
        // 110xxxxx: 2バイト文字
        length = 2;
        continuation = 1;
        cp = lead & 0x1F;
        min_cp = 0x80;
    } else if ((lead & 0xF0) == 0xE0) {
        // 1110xxxx: 3バイト文字
        length = 3;
        continuation = 2;
        cp = lead & 0x0F;
        min_cp = 0x800;
    } else if ((lead & 0xF8) == 0xF0) {
        // 11110xxx: 4バイト文字
        length = 4;
        continuation = 3;
        cp = lead & 0x07;
        min_cp = 0x10000;
    } else {
        // 10xxxxxx（続きバイトの単独）や 0xF8 以上は不正
        return {lead, 1};
    }

    // 文字の途中で文字列が終わる場合は不正
    if (pos + length > s.size()) {
        return {lead, 1};
    }

    // 続きのバイトを 6 ビットずつ取り出す
    for (std::size_t i = 1; i <= continuation; ++i) {
        const auto b = static_cast<unsigned char>(s[pos + i]);
        if ((b & 0xC0) != 0x80) {
            return {lead, 1};
        }
        cp = (cp << 6) | (b & 0x3F);
    }

    // 最短の符号化でないもの、サロゲート、上限超えは不正とする
    if (cp < min_cp || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
        return {lead, 1};
    }

    return {cp, length};
}

/*
{
  "責務": { "is_wide_range": "コードポイントが全角として扱う範囲に入るかを、範囲表で判定する" },
  "処理": [
    "全角として扱う範囲の表を先頭から照合する",
    "範囲に含まれれば true を返す"
  ],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "全角の範囲に含まれる場合 true" },
  "補足": [
    "範囲は設計書の主要範囲（かな・CJK・全角英数記号・ハングル・一部の絵文字）に限る",
    "完全な East Asian Width の表ではない"
  ]
}
*/
inline bool is_wide_range(char32_t cp) {
    // 全角として扱う範囲の表（開始・終了は両端を含む）
    struct Range {
        char32_t first;
        char32_t last;
    };
    static constexpr Range kWide[] = {
        {0x1100, 0x115F},    // ハングル字母（初声）
        {0x2E80, 0x303E},    // CJK 部首補助・記号（、。「」 など。U+3000 を含む）
        {0x3041, 0x3096},    // ひらがな
        {0x3099, 0x30FF},    // 結合記号・カタカナ（ー を含む）
        {0x3131, 0x318E},    // ハングル互換字母
        {0x3190, 0x31E3},    // 漢文・CJK 筆画
        {0x3200, 0x4DBF},    // 囲み文字・CJK 拡張 A
        {0x4E00, 0x9FFF},    // CJK 統合漢字
        {0xA000, 0xA4CF},    // 彝文字
        {0xAC00, 0xD7A3},    // ハングル音節
        {0xF900, 0xFAFF},    // CJK 互換漢字
        {0xFE30, 0xFE4F},    // CJK 互換形
        {0xFF01, 0xFF60},    // 全角英数・記号
        {0xFFE0, 0xFFE6},    // 全角記号（￠ ￡ など）
        {0x1F300, 0x1F64F},  // 絵文字（一部）
        {0x1F900, 0x1F9FF},  // 補助記号・絵文字（一部）
        {0x20000, 0x3FFFD},  // CJK 統合漢字拡張 B 以降
    };

    // 表を先頭から照合する
    for (const Range& r : kWide) {
        if (cp >= r.first && cp <= r.last) {
            return true;
        }
    }
    return false;
}

}  // namespace detail

/*
{
  "責務": { "count_codepoints": "UTF-8 文字列に含まれる文字（コードポイント）の数を返す" },
  "処理": [
    "先頭から1文字ずつデコードする",
    "文字の数を1ずつ増やす",
    "末尾に達したら数を返す"
  ],
  "引数": { "s": "数える UTF-8 の文字列" },
  "戻り値": { "count": "文字数。空文字列なら 0" },
  "エラー": { "不正な UTF-8": "例外は投げず、不正なバイトは1バイト1文字として数える" },
  "補足": [
    "結合文字は別の文字として数える（結合形は対象外）"
  ]
}
*/
inline std::size_t count_codepoints(std::string_view s) {
    // 文字数の合計
    std::size_t count = 0;
    // 次に読むバイトの位置
    std::size_t pos = 0;

    while (pos < s.size()) {
        pos += detail::decode_at(s, pos).length;
        ++count;
    }
    return count;
}

/*
{
  "責務": { "is_fullwidth": "コードポイントが全角（表示幅 2）かどうかを判定する" },
  "処理": ["全角の範囲表で照合する"],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "全角なら true、半角（幅 1）なら false" },
  "補足": [
    "範囲は設計書の主要範囲に限る（かな・カタカナ・CJK・全角英数記号・ハングル・一部の絵文字）",
    "半角カタカナ（U+FF61〜U+FF9F）は半角として false を返す"
  ]
}
*/
inline bool is_fullwidth(char32_t cp) {
    return detail::is_wide_range(cp);
}

/*
{
  "責務": { "display_width": "UTF-8 文字列の表示幅を返す（全角は 2、半角は 1）" },
  "処理": [
    "先頭から1文字ずつデコードする",
    "コードポイントが全角なら 2、それ以外は 1 を加算する",
    "末尾に達したら合計を返す"
  ],
  "引数": { "s": "表示幅を数える UTF-8 の文字列" },
  "戻り値": { "width": "表示幅。空文字列なら 0" },
  "エラー": { "不正な UTF-8": "例外は投げず、不正なバイトは半角（幅 1）として数える" },
  "補足": [
    "結合文字の幅は 0 にせず、1文字として数える",
    "制御文字などの特殊な幅は扱わない"
  ]
}
*/
inline std::size_t display_width(std::string_view s) {
    // 表示幅の合計
    std::size_t width = 0;
    // 次に読むバイトの位置
    std::size_t pos = 0;

    while (pos < s.size()) {
        // 1文字をデコードし、全角なら 2、それ以外は 1 を加える
        const detail::DecodedChar c = detail::decode_at(s, pos);
        width += is_fullwidth(c.cp) ? 2 : 1;
        pos += c.length;
    }
    return width;
}

}  // namespace utf8_text
}  // namespace olj
