#pragma once

#include <cstddef>
#include <string>

namespace width_convert {

namespace detail {

// 半角の可視文字（U+0021〜U+007E）と全角（U+FF01〜U+FF5E）の差
inline constexpr char32_t kFullwidthOffset = 0xFEE0;
// 半角スペース U+0020
inline constexpr char32_t kHalfwidthSpace = 0x0020;
// 全角スペース U+3000
inline constexpr char32_t kFullwidthSpace = 0x3000;
// 半角の可視文字の先頭 U+0021（「!」）
inline constexpr char32_t kHalfwidthFirst = 0x0021;
// 半角の可視文字の末尾 U+007E（「~」）
inline constexpr char32_t kHalfwidthLast = 0x007E;
// 全角の英数記号の先頭 U+FF01（「！」）
inline constexpr char32_t kFullwidthFirst = 0xFF01;
// 全角の英数記号の末尾 U+FF5E（「～」）
inline constexpr char32_t kFullwidthLast = 0xFF5E;

/*
{
  "責務": { "in_range": "コードポイントが範囲の中（両端を含む）にあるかを判定する" },
  "処理": ["先頭以上かつ末尾以下かを比べる"],
  "引数": {
    "cp": "判定するコードポイント",
    "first": "範囲の先頭（含む）",
    "last": "範囲の末尾（含む）"
  },
  "戻り値": { "bool": "範囲の中なら true" }
}
*/
inline bool in_range(char32_t cp, char32_t first, char32_t last) noexcept {
    return cp >= first && cp <= last;
}

}  // namespace detail

/*
{
  "責務": { "to_fullwidth": "1文字の半角の英数記号・空白を全角にする" },
  "処理": [
    "U+0021〜U+007E なら 0xFEE0 を足して全角にする",
    "U+0020 なら全角スペース U+3000 にする",
    "それ以外（対象外）はそのまま返す"
  ],
  "引数": { "cp": "変換するコードポイント" },
  "戻り値": { "char32_t": "全角にしたコードポイント。対象外は cp のまま" },
  "エラー": {},
  "補足": [
    "例外は投げない（noexcept）",
    "カタカナ・漢字などの対象外の文字は変換しない"
  ]
}
*/
inline char32_t to_fullwidth(char32_t cp) noexcept {
    // 半角の可視文字（U+0021〜U+007E）を全角（U+FF01〜U+FF5E）へ移す
    if (detail::in_range(cp, detail::kHalfwidthFirst, detail::kHalfwidthLast)) {
        return cp + detail::kFullwidthOffset;
    }
    // 半角スペースは全角スペースへ移す
    if (cp == detail::kHalfwidthSpace) {
        return detail::kFullwidthSpace;
    }
    // 対象外はそのまま返す
    return cp;
}

/*
{
  "責務": { "to_halfwidth": "1文字の全角の英数記号・空白を半角にする" },
  "処理": [
    "U+FF01〜U+FF5E なら 0xFEE0 を引いて半角にする",
    "U+3000 なら半角スペース U+0020 にする",
    "それ以外（対象外）はそのまま返す"
  ],
  "引数": { "cp": "変換するコードポイント" },
  "戻り値": { "char32_t": "半角にしたコードポイント。対象外は cp のまま" },
  "エラー": {},
  "補足": [
    "例外は投げない（noexcept）",
    "半角カタカナ・カタカナ・漢字などの対象外の文字は変換しない"
  ]
}
*/
inline char32_t to_halfwidth(char32_t cp) noexcept {
    // 全角の英数記号（U+FF01〜U+FF5E）を半角（U+0021〜U+007E）へ移す
    if (detail::in_range(cp, detail::kFullwidthFirst, detail::kFullwidthLast)) {
        return cp - detail::kFullwidthOffset;
    }
    // 全角スペースは半角スペースへ移す
    if (cp == detail::kFullwidthSpace) {
        return detail::kHalfwidthSpace;
    }
    // 対象外はそのまま返す
    return cp;
}

/*
{
  "責務": { "to_fullwidth": "文字列の半角の英数記号・空白を全角にした新しい文字列を返す" },
  "処理": [
    "結果の文字列を入力と同じ長さで用意する",
    "各文字を1文字版の to_fullwidth で変換する"
  ],
  "引数": { "s": "変換元の文字列（変更しない）" },
  "戻り値": { "std::u32string": "全角にした新しい文字列" },
  "エラー": {},
  "補足": [
    "メモリ確保に失敗すると std::bad_alloc を投げることがある（noexcept ではない）",
    "対象外の文字はそのまま残す"
  ]
}
*/
inline std::u32string to_fullwidth(const std::u32string& s) {
    // 入力と同じ長さの結果を用意する
    std::u32string result(s.size(), U'\0');
    // 1文字ずつ変換する
    for (std::size_t i = 0; i < s.size(); ++i) {
        result[i] = to_fullwidth(s[i]);
    }
    return result;
}

/*
{
  "責務": { "to_halfwidth": "文字列の全角の英数記号・空白を半角にした新しい文字列を返す" },
  "処理": [
    "結果の文字列を入力と同じ長さで用意する",
    "各文字を1文字版の to_halfwidth で変換する"
  ],
  "引数": { "s": "変換元の文字列（変更しない）" },
  "戻り値": { "std::u32string": "半角にした新しい文字列" },
  "エラー": {},
  "補足": [
    "メモリ確保に失敗すると std::bad_alloc を投げることがある（noexcept ではない）",
    "対象外の文字はそのまま残す"
  ]
}
*/
inline std::u32string to_halfwidth(const std::u32string& s) {
    // 入力と同じ長さの結果を用意する
    std::u32string result(s.size(), U'\0');
    // 1文字ずつ変換する
    for (std::size_t i = 0; i < s.size(); ++i) {
        result[i] = to_halfwidth(s[i]);
    }
    return result;
}

}  // namespace width_convert
