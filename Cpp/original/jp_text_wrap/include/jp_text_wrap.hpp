#pragma once

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace jp_text_wrap {

namespace detail {

// 行頭禁止の文字の表（この文字は行頭に置かない。表示幅の制限を優先する）
inline constexpr char32_t kNoLineStartChars[] = {
    0x3001,  // 、 読点
    0x3002,  // 。 句点
    0x300D,  // 」 閉じ鉤括弧
    0x300F,  // 』 閉じ二重鉤括弧
    0x3009,  // 〉 閉じ山括弧
    0x300B,  // 》 閉じ二重山括弧
    0x3011,  // 】 閉じ隅付き括弧
    0x3015,  // 〕 閉じ亀甲括弧
    0xFF09,  // ） 全角の閉じ丸括弧
    0xFF3D,  // ］ 全角の閉じ角括弧
    0xFF5D,  // ｝ 全角の閉じ波括弧
    0x30FB,  // ・ 中点
    0x30FC,  // ー 長音
    0x3041,  // ぁ 小書きのひらがな
    0x3043,  // ぃ
    0x3045,  // ぅ
    0x3047,  // ぇ
    0x3049,  // ぉ
    0x3063,  // っ
    0x3083,  // ゃ
    0x3085,  // ゅ
    0x3087,  // ょ
    0x308E,  // ゎ
    0x30A1,  // ァ 小書きのカタカナ
    0x30A3,  // ィ
    0x30A5,  // ゥ
    0x30A7,  // ェ
    0x30A9,  // ォ
    0x30C3,  // ッ
    0x30E3,  // ャ
    0x30E5,  // ュ
    0x30E7,  // ョ
    0x30EE,  // ヮ
    0xFF01,  // ！ 全角の感嘆符
    0xFF1F,  // ？ 全角の疑問符
};

/*
{
  "責務": { "contains_char": "文字の表の中に指定の文字があるかを調べる" },
  "処理": [
    "表の要素を先頭から順に比べる",
    "一致する要素があれば true を返す"
  ],
  "引数": {
    "table": "調べる文字の表（配列の参照）",
    "c": "探す文字"
  },
  "戻り値": { "found": "表に含まれれば true、含まれなければ false" },
  "エラー": {},
  "補足": ["表は小さいので線形探索で十分とする", "例外は投げない"]
}
*/
template <std::size_t N>
inline bool contains_char(const char32_t (&table)[N], char32_t c) noexcept {
    // 表の各要素を順に比べる
    for (std::size_t i = 0; i < N; ++i) {
        if (table[i] == c) {
            return true;
        }
    }
    return false;
}

/*
{
  "責務": { "is_no_line_start": "文字が行頭禁止の表に含まれるかを返す" },
  "処理": ["行頭禁止の表から文字を探す"],
  "引数": { "c": "調べる文字" },
  "戻り値": { "forbidden": "行頭禁止の文字なら true、それ以外は false" },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
inline bool is_no_line_start(char32_t c) noexcept {
    // 行頭禁止の表に含まれるか
    return contains_char(kNoLineStartChars, c);
}

}  // namespace detail

/*
{
  "責務": { "display_width(char32_t)": "1 文字の表示幅（0・1・2）を返す" },
  "処理": [
    "制御文字（U+0000〜U+001F、U+007F）は 0 を返す",
    "ASCII（U+0020〜U+007E）は 1 を返す",
    "結合文字（U+0300〜U+036F、U+3099、U+309A）は 0 を返す",
    "半角カナ（U+FF61〜U+FF9F）は 1 を返す",
    "それ以外（全角・CJK など）は 2 を返す"
  ],
  "引数": { "c": "表示幅を調べる 1 文字" },
  "戻り値": { "width": "表示幅（0・1・2 のいずれか）" },
  "エラー": {},
  "補足": ["例外は投げない", "U+0080〜U+009F も規則どおり 2 とする"]
}
*/
inline int display_width(char32_t c) noexcept {
    // 制御文字は幅 0
    if (c <= 0x1F || c == 0x7F) {
        return 0;
    }
    // ASCII の印字可能文字は幅 1
    if (c >= 0x20 && c <= 0x7E) {
        return 1;
    }
    // 結合用の発音区別符号は幅 0
    if (c >= 0x300 && c <= 0x36F) {
        return 0;
    }
    // 濁点・半濁点の結合形は幅 0
    if (c == 0x3099 || c == 0x309A) {
        return 0;
    }
    // 半角カナは幅 1
    if (c >= 0xFF61 && c <= 0xFF9F) {
        return 1;
    }
    // それ以外の全角・CJK は幅 2
    return 2;
}

/*
{
  "責務": { "display_width(u32string)": "文字列の表示幅の合計を返す" },
  "処理": ["先頭から各文字の表示幅を足し合わせる"],
  "引数": { "text": "表示幅を調べる文字列" },
  "戻り値": { "width": "文字列の表示幅の合計（空文字列なら 0）" },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
inline int display_width(const std::u32string& text) {
    // 合計の表示幅
    int total = 0;
    for (const char32_t c : text) {
        total += display_width(c);
    }
    return total;
}

namespace detail {

/*
{
  "責務": { "line_end": "start から始まる 1 行の終わりの添字を貪欲に求める" },
  "処理": [
    "先頭の文字は幅に関係なく必ず行に入れる（無限ループを避けるため）",
    "以降は幅 0 の文字を無条件に行へ入れる",
    "幅が 1 以上の文字は、入れると width を超える時点で行を終える"
  ],
  "引数": {
    "text": "折り返す文字列",
    "start": "行の先頭の添字",
    "width": "許容する表示幅（1 以上）"
  },
  "戻り値": { "end": "行の終わりの添字（この添字の文字は次の行の先頭）" },
  "エラー": {},
  "補足": [
    "幅 0 の文字の直前では分けない",
    "start が文字列の長さ以上なら呼ばないこと"
  ]
}
*/
inline std::size_t line_end(const std::u32string& text, std::size_t start, std::size_t width) {
    // 行の表示幅の合計
    std::size_t used = 0;
    std::size_t end = start;
    while (end < text.size()) {
        const std::size_t w = static_cast<std::size_t>(display_width(text[end]));
        // 行に 1 文字以上あり、幅 1 以上の文字が入らなければ行を終える
        if (end > start && w > 0 && used + w > width) {
            break;
        }
        used += w;
        ++end;
    }
    return end;
}

/*
{
  "責務": { "pull_no_line_start": "行頭に来る行頭禁止の文字を前の行へ含められるか判定し、含められる時は行の終わりを進める" },
  "処理": [
    "行が空（end が start と同じ）なら何もしない",
    "end の文字が行頭禁止でなければ何もしない",
    "前の行の幅に end の文字を足して width 以内なら、その文字を前の行に含める",
    "含めた直後の幅 0 の文字も同じ行に含める"
  ],
  "引数": {
    "text": "折り返す文字列",
    "start": "前の行の先頭の添字",
    "end": "現在の行の終わりの添字",
    "width": "許容する表示幅（1 以上）"
  },
  "戻り値": { "end": "調整後の行の終わりの添字" },
  "エラー": {},
  "補足": [
    "前の行が 0 文字になる場合は含めない",
    "幅の制限を守るため、含められない時は前倒しせず元の位置を返す",
    "現在の全角の行頭禁止文字は幅 2 のため、貪欲な折り返しでは含められない場合が多い"
  ]
}
*/
inline std::size_t pull_no_line_start(const std::u32string& text, std::size_t start,
                                      std::size_t end, std::size_t width) {
    // 行が空、または文字列の終わりなら調整しない
    if (end <= start || end >= text.size()) {
        return end;
    }
    // 行頭禁止の文字でなければ調整しない
    if (!is_no_line_start(text[end])) {
        return end;
    }
    // 前の行の表示幅の合計
    std::size_t used = 0;
    for (std::size_t i = start; i < end; ++i) {
        used += static_cast<std::size_t>(display_width(text[i]));
    }
    // 行頭禁止の文字を足しても width 以内なら前の行に含める
    const std::size_t w = static_cast<std::size_t>(display_width(text[end]));
    if (used + w > width) {
        return end;
    }
    std::size_t next = end + 1;
    // 直後の幅 0 の文字（結合文字）も同じ行に残す
    while (next < text.size() && display_width(text[next]) == 0) {
        ++next;
    }
    return next;
}

}  // namespace detail

/*
{
  "責務": { "wrap_positions": "表示幅 width で折り返したときの、各行の先頭の添字の一覧を返す" },
  "処理": [
    "width が 0 なら例外を投げる",
    "先頭から貪欲に 1 行の終わりを求める",
    "行頭禁止の文字なら、幅の制限内で前の行へ含める",
    "行の終わりが文字列の途中なら、その添字を一覧に追加する",
    "文字列の終わりまで繰り返す"
  ],
  "引数": {
    "text": "折り返す文字列",
    "width": "許容する表示幅（1 以上）"
  },
  "戻り値": { "points": "折り返し後の各行の先頭の添字（昇順。先頭の 0 は含まない）" },
  "エラー": { "std::invalid_argument": "width が 0 のとき" },
  "補足": [
    "空文字列なら空の一覧を返す",
    "幅 1 を超える 1 文字は、その文字だけで 1 行にする",
    "幅 0 の文字の直前では折り返さない"
  ]
}
*/
inline std::vector<std::size_t> wrap_positions(const std::u32string& text, std::size_t width) {
    // 幅 0 では 1 文字も置けないので例外にする
    if (width == 0) {
        throw std::invalid_argument("jp_text_wrap::wrap_positions: width は 1 以上を指定してください");
    }
    // 折り返し位置の一覧
    std::vector<std::size_t> points;
    const std::size_t n = text.size();
    std::size_t start = 0;
    while (start < n) {
        // 貪欲に 1 行の終わりを求める
        std::size_t end = detail::line_end(text, start, width);
        // 行頭禁止の文字を前の行へ含められるなら含める
        end = detail::pull_no_line_start(text, start, end, width);
        // 文字列の途中で切れたら、次の行の先頭の添字を記録する
        if (end < n) {
            points.push_back(end);
        }
        start = end;
    }
    return points;
}

}  // namespace jp_text_wrap
