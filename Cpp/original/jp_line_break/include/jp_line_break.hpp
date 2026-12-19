#pragma once

#include <cstddef>
#include <string>
#include <vector>

namespace jp_line_break {

namespace detail {

// 行頭禁止の文字の表（次の文字がこれなら、その前で折り返さない）
inline constexpr char32_t kNoLineStartChars[] = {
    0x3001,  // 、 読点
    0x3002,  // 。 句点
    0x30FB,  // ・ 中点
    0x30FC,  // ー 長音
    0x300D,  // 」 閉じ鉤括弧
    0x300F,  // 』 閉じ二重鉤括弧
    0x3009,  // 〉 閉じ山括弧
    0x300B,  // 》 閉じ二重山括弧
    0x3011,  // 】 閉じ隅付き括弧
    0x3015,  // 〕 閉じ亀甲括弧
    0xFF09,  // ） 全角の閉じ丸括弧
    0xFF3D,  // ］ 全角の閉じ角括弧
    0xFF5D,  // ｝ 全角の閉じ波括弧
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

// 行末禁止の文字の表（この文字の後では折り返さない）
inline constexpr char32_t kNoLineEndChars[] = {
    0x300C,  // 「 開き鉤括弧
    0x300E,  // 『 開き二重鉤括弧
    0x3008,  // 〈 開き山括弧
    0x300A,  // 《 開き二重山括弧
    0x3010,  // 【 開き隅付き括弧
    0x3014,  // 〔 開き亀甲括弧
    0xFF08,  // （ 全角の開き丸括弧
    0xFF3B,  // ［ 全角の開き角括弧
    0xFF5B,  // ｛ 全角の開き波括弧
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
  "責務": { "is_ascii_alnum": "文字が半角の英数字（0-9・A-Z・a-z）かを調べる" },
  "処理": ["数字・英大文字・英小文字のいずれかの範囲に入るかを判定する"],
  "引数": { "c": "調べる文字" },
  "戻り値": { "is_alnum": "半角の英数字なら true、それ以外は false" },
  "補足": ["全角の英数字は対象外とする"]
}
*/
inline bool is_ascii_alnum(char32_t c) noexcept {
    // 数字の範囲
    if (c >= U'0' && c <= U'9') {
        return true;
    }
    // 英大文字の範囲
    if (c >= U'A' && c <= U'Z') {
        return true;
    }
    // 英小文字の範囲
    return c >= U'a' && c <= U'z';
}

}  // namespace detail

/*
{
  "責務": { "can_break_before": "次の文字の前で折り返してよいかを返す" },
  "処理": ["次の文字が行頭禁止の表に含まれるかを調べる", "含まれれば折り返さないので false を返す", "含まれなければ true を返す"],
  "引数": { "next": "折り返し位置の直後にくる文字" },
  "戻り値": { "allowed": "折り返してよければ true、行頭禁止の文字なら false" },
  "エラー": {},
  "補足": ["例外は投げない", "英数字の判定は含まない（can_break_between で扱う）"]
}
*/
inline bool can_break_before(char32_t next) noexcept {
    // 行頭禁止の文字なら、その前では折り返さない
    return !detail::contains_char(detail::kNoLineStartChars, next);
}

/*
{
  "責務": { "can_break_after": "直前の文字の後で折り返してよいかを返す" },
  "処理": ["直前の文字が行末禁止の表に含まれるかを調べる", "含まれれば折り返さないので false を返す", "含まれなければ true を返す"],
  "引数": { "prev": "折り返し位置の直前にある文字" },
  "戻り値": { "allowed": "折り返してよければ true、行末禁止の文字なら false" },
  "エラー": {},
  "補足": ["例外は投げない", "英数字の判定は含まない（can_break_between で扱う）"]
}
*/
inline bool can_break_after(char32_t prev) noexcept {
    // 行末禁止の文字なら、その後では折り返さない
    return !detail::contains_char(detail::kNoLineEndChars, prev);
}

/*
{
  "責務": { "can_break_between": "直前と直後の文字の間で折り返してよいかを返す" },
  "処理": [
    "直前の文字の後で折り返せるかを調べる",
    "直後の文字の前で折り返せるかを調べる",
    "両方の文字が半角の英数字なら折り返さない",
    "すべて満たす場合だけ true を返す"
  ],
  "引数": {
    "prev": "折り返し位置の直前にある文字",
    "next": "折り返し位置の直後にある文字"
  },
  "戻り値": { "allowed": "その間で折り返してよければ true" },
  "エラー": {},
  "補足": [
    "can_break_after(prev) && can_break_before(next) に、半角の英数字どうしの禁止を加えた判定",
    "例外は投げない"
  ]
}
*/
inline bool can_break_between(char32_t prev, char32_t next) noexcept {
    // 半角の英数字どうしの間では折り返さない
    if (detail::is_ascii_alnum(prev) && detail::is_ascii_alnum(next)) {
        return false;
    }
    return can_break_after(prev) && can_break_before(next);
}

/*
{
  "責務": { "find_break_points": "文字列の中で折り返してよい位置の添字を昇順で返す" },
  "処理": [
    "添字 1 から長さ未満まで順に見る",
    "添字 i の前後の文字（text[i-1] と text[i]）について can_break_between を調べる",
    "折り返してよければ添字 i を結果に追加する"
  ],
  "引数": { "text": "折り返し位置を調べる文字列" },
  "戻り値": { "points": "折り返してよい添字の一覧（昇順。0 と長さは含まない）" },
  "エラー": { "std::bad_alloc": "結果の一覧のメモリ確保に失敗した場合" },
  "補足": [
    "添字 i は text[i-1] と text[i] の間を表す",
    "文字列が空か 1 文字なら空の一覧を返す"
  ]
}
*/
inline std::vector<std::size_t> find_break_points(const std::u32string& text) {
    std::vector<std::size_t> points;
    // 先頭（添字 0）と末尾（長さ）は折り返し位置に含めない
    for (std::size_t i = 1; i < text.size(); ++i) {
        if (can_break_between(text[i - 1], text[i])) {
            points.push_back(i);
        }
    }
    return points;
}

}  // namespace jp_line_break
