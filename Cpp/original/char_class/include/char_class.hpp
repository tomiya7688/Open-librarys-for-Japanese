#pragma once

#include <cstdint>

namespace char_class {

/*
{
  "責務": { "CharClass": "1文字（コードポイント）が属する文字の種類を表す列挙型" },
  "処理": [],
  "補足": [
    "値は Hiragana・Katakana・Kanji・FullwidthAscii・HalfwidthKatakana・Ascii・Other の順",
    "Other は、どの種類にも当てはまらない文字と、U+10FFFF を超える値を表す"
  ]
}
*/
enum class CharClass {
    Hiragana,
    Katakana,
    Kanji,
    FullwidthAscii,
    HalfwidthKatakana,
    Ascii,
    Other,
};

namespace detail {

// Unicode の最大コードポイント（これを超える値は判定の対象外）
inline constexpr char32_t kMaxCodepoint = 0x10FFFF;

/*
{
  "責務": { "Range": "開始と終了のコードポイントで表す、両端を含む範囲" },
  "フィールド": {
    "first": "範囲の先頭のコードポイント（含む）",
    "last": "範囲の末尾のコードポイント（含む）"
  },
  "補足": [
    "内部実装の詳細であり、利用者が直接使う型ではない"
  ]
}
*/
struct Range {
    char32_t first;
    char32_t last;
};

// ASCII の範囲（制御文字と空白 U+0020 は含まない）
inline constexpr Range kAscii{0x0021, 0x007E};
// ひらがなの範囲
inline constexpr Range kHiragana{0x3040, 0x309F};
// カタカナの範囲（「・」U+30FB と「ー」U+30FC を含む）
inline constexpr Range kKatakana{0x30A0, 0x30FF};
// 半角カタカナの範囲
inline constexpr Range kHalfwidthKatakana{0xFF65, 0xFF9F};
// CJK 統合漢字の範囲
inline constexpr Range kCjkUnified{0x4E00, 0x9FFF};
// CJK 統合漢字拡張 A の範囲
inline constexpr Range kCjkExtensionA{0x3400, 0x4DBF};
// 全角英数記号の範囲
inline constexpr Range kFullwidthAscii{0xFF01, 0xFF5E};

/*
{
  "責務": { "in_range": "コードポイントが範囲の中（両端を含む）にあるかを判定する" },
  "処理": ["先頭以上かつ末尾以下かを比べる"],
  "引数": {
    "cp": "判定するコードポイント",
    "r": "照合する範囲"
  },
  "戻り値": { "bool": "範囲の中なら true" }
}
*/
inline bool in_range(char32_t cp, Range r) noexcept {
    return cp >= r.first && cp <= r.last;
}

}  // namespace detail

/*
{
  "責務": { "classify": "コードポイントが属する文字の種類を範囲表で判定する" },
  "処理": [
    "U+10FFFF を超える値なら Other を返す",
    "ASCII・ひらがな・カタカナ・半角カタカナ・漢字（統合漢字と拡張 A）・全角英数記号の順に範囲を照合する",
    "どの範囲にも当てはまらなければ Other を返す"
  ],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "CharClass": "文字の種類。判定の対象外・範囲外は Other" },
  "補足": [
    "例外は投げない（noexcept）",
    "範囲は設計書の主要範囲に限る"
  ]
}
*/
inline CharClass classify(char32_t cp) noexcept {
    // U+10FFFF を超える値は判定の対象外
    if (cp > detail::kMaxCodepoint) {
        return CharClass::Other;
    }
    // 範囲表を先頭から照合する
    if (detail::in_range(cp, detail::kAscii)) {
        return CharClass::Ascii;
    }
    if (detail::in_range(cp, detail::kHiragana)) {
        return CharClass::Hiragana;
    }
    if (detail::in_range(cp, detail::kKatakana)) {
        return CharClass::Katakana;
    }
    if (detail::in_range(cp, detail::kHalfwidthKatakana)) {
        return CharClass::HalfwidthKatakana;
    }
    if (detail::in_range(cp, detail::kCjkUnified) ||
        detail::in_range(cp, detail::kCjkExtensionA)) {
        return CharClass::Kanji;
    }
    if (detail::in_range(cp, detail::kFullwidthAscii)) {
        return CharClass::FullwidthAscii;
    }
    return CharClass::Other;
}

/*
{
  "責務": { "is_hiragana": "コードポイントがひらがなかどうかを判定する" },
  "処理": ["classify の結果がひらがなかを比べる"],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "ひらがななら true" },
  "補足": ["「ー」（U+30FC）はカタカナなので false になる"]
}
*/
inline bool is_hiragana(char32_t cp) noexcept {
    return classify(cp) == CharClass::Hiragana;
}

/*
{
  "責務": { "is_katakana": "コードポイントがカタカナ（半角カタカナを含む）かどうかを判定する" },
  "処理": ["classify の結果が全角カタカナか半角カタカナかを比べる"],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "カタカナ（全角・半角）なら true" },
  "補足": ["「ー」（U+30FC）と「・」（U+30FB）は全角カタカナとして true になる"]
}
*/
inline bool is_katakana(char32_t cp) noexcept {
    const CharClass c = classify(cp);
    return c == CharClass::Katakana || c == CharClass::HalfwidthKatakana;
}

/*
{
  "責務": { "is_kanji": "コードポイントが漢字（CJK 統合漢字と拡張 A）かどうかを判定する" },
  "処理": ["classify の結果が漢字かを比べる"],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "漢字なら true" },
  "補足": ["範囲は設計書の主要範囲に限る（CJK 統合漢字と CJK 拡張 A）"]
}
*/
inline bool is_kanji(char32_t cp) noexcept {
    return classify(cp) == CharClass::Kanji;
}

/*
{
  "責務": { "is_fullwidth_ascii": "コードポイントが全角の英数字・記号かどうかを判定する" },
  "処理": ["classify の結果が全角英数記号かを比べる"],
  "引数": { "cp": "判定するコードポイント" },
  "戻り値": { "bool": "全角英数記号（U+FF01〜U+FF5E）なら true" },
  "補足": ["全角スペース（U+3000）は対象外として false になる"]
}
*/
inline bool is_fullwidth_ascii(char32_t cp) noexcept {
    return classify(cp) == CharClass::FullwidthAscii;
}

}  // namespace char_class
