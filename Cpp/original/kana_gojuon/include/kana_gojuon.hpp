#pragma once

#include <cstddef>

namespace kana_gojuon {

/*
{
  "責務": { "Row": "五十音の行を表す。None は行に含まれない文字" },
  "補足": ["None, A, Ka, Sa, Ta, Na, Ha, Ma, Ya, Ra, Wa の順"]
}
*/
enum class Row { None, A, Ka, Sa, Ta, Na, Ha, Ma, Ya, Ra, Wa };

/*
{
  "責務": { "Dan": "五十音の段を表す。None は段に含まれない文字" },
  "補足": ["None, A, I, U, E, O の順"]
}
*/
enum class Dan { None, A, I, U, E, O };

namespace detail {

/*
{
  "責務": { "Entry": "ひらがな 1 字分の行と段の組" },
  "フィールド": {
    "row": "行（五十音でなければ Row::None）",
    "dan": "段（五十音でなければ Dan::None）"
  }
}
*/
struct Entry {
    Row row;
    Dan dan;
};

// ひらがなの表（U+3041〜U+3096 の 86 字を、コードポイント順に並べる）。
// 添字は コードポイント - 0x3041 で求める。
// 小書きの仮名は基になる仮名の行と段に含め、っ・ゕ・ゖ・ゔ・ん・濁点などは行なしとする。
inline constexpr Entry kHiraganaTable[] = {
    {Row::A, Dan::A},     // U+3041 ぁ
    {Row::A, Dan::A},     // U+3042 あ
    {Row::A, Dan::I},     // U+3043 ぃ
    {Row::A, Dan::I},     // U+3044 い
    {Row::A, Dan::U},     // U+3045 ぅ
    {Row::A, Dan::U},     // U+3046 う
    {Row::A, Dan::E},     // U+3047 ぇ
    {Row::A, Dan::E},     // U+3048 え
    {Row::A, Dan::O},     // U+3049 ぉ
    {Row::A, Dan::O},     // U+304A お
    {Row::Ka, Dan::A},    // U+304B か
    {Row::Ka, Dan::A},    // U+304C が
    {Row::Ka, Dan::I},    // U+304D き
    {Row::Ka, Dan::I},    // U+304E ぎ
    {Row::Ka, Dan::U},    // U+304F く
    {Row::Ka, Dan::U},    // U+3050 ぐ
    {Row::Ka, Dan::E},    // U+3051 け
    {Row::Ka, Dan::E},    // U+3052 げ
    {Row::Ka, Dan::O},    // U+3053 こ
    {Row::Ka, Dan::O},    // U+3054 ご
    {Row::Sa, Dan::A},    // U+3055 さ
    {Row::Sa, Dan::A},    // U+3056 ざ
    {Row::Sa, Dan::I},    // U+3057 し
    {Row::Sa, Dan::I},    // U+3058 じ
    {Row::Sa, Dan::U},    // U+3059 す
    {Row::Sa, Dan::U},    // U+305A ず
    {Row::Sa, Dan::E},    // U+305B せ
    {Row::Sa, Dan::E},    // U+305C ぜ
    {Row::Sa, Dan::O},    // U+305D そ
    {Row::Sa, Dan::O},    // U+305E ぞ
    {Row::Ta, Dan::A},    // U+305F た
    {Row::Ta, Dan::A},    // U+3060 だ
    {Row::Ta, Dan::I},    // U+3061 ち
    {Row::Ta, Dan::I},    // U+3062 ぢ
    {Row::None, Dan::None}, // U+3063 っ（小書きのつ。行なし）
    {Row::Ta, Dan::U},    // U+3064 つ
    {Row::Ta, Dan::U},    // U+3065 づ
    {Row::Ta, Dan::E},    // U+3066 て
    {Row::Ta, Dan::E},    // U+3067 で
    {Row::Ta, Dan::O},    // U+3068 と
    {Row::Ta, Dan::O},    // U+3069 ど
    {Row::Na, Dan::A},    // U+306A な
    {Row::Na, Dan::I},    // U+306B に
    {Row::Na, Dan::U},    // U+306C ぬ
    {Row::Na, Dan::E},    // U+306D ね
    {Row::Na, Dan::O},    // U+306E の
    {Row::Ha, Dan::A},    // U+306F は
    {Row::Ha, Dan::A},    // U+3070 ば
    {Row::Ha, Dan::A},    // U+3071 ぱ
    {Row::Ha, Dan::I},    // U+3072 ひ
    {Row::Ha, Dan::I},    // U+3073 び
    {Row::Ha, Dan::I},    // U+3074 ぴ
    {Row::Ha, Dan::U},    // U+3075 ふ
    {Row::Ha, Dan::U},    // U+3076 ぶ
    {Row::Ha, Dan::U},    // U+3077 ぷ
    {Row::Ha, Dan::E},    // U+3078 へ
    {Row::Ha, Dan::E},    // U+3079 べ
    {Row::Ha, Dan::E},    // U+307A ぺ
    {Row::Ha, Dan::O},    // U+307B ほ
    {Row::Ha, Dan::O},    // U+307C ぼ
    {Row::Ha, Dan::O},    // U+307D ぽ
    {Row::Ma, Dan::A},    // U+307E ま
    {Row::Ma, Dan::I},    // U+307F み
    {Row::Ma, Dan::U},    // U+3080 む
    {Row::Ma, Dan::E},    // U+3081 め
    {Row::Ma, Dan::O},    // U+3082 も
    {Row::Ya, Dan::A},    // U+3083 ゃ（小書き）
    {Row::Ya, Dan::A},    // U+3084 や
    {Row::Ya, Dan::U},    // U+3085 ゅ（小書き）
    {Row::Ya, Dan::U},    // U+3086 ゆ
    {Row::Ya, Dan::O},    // U+3087 ょ（小書き）
    {Row::Ya, Dan::O},    // U+3088 よ
    {Row::Ra, Dan::A},    // U+3089 ら
    {Row::Ra, Dan::I},    // U+308A り
    {Row::Ra, Dan::U},    // U+308B る
    {Row::Ra, Dan::E},    // U+308C れ
    {Row::Ra, Dan::O},    // U+308D ろ
    {Row::Wa, Dan::A},    // U+308E ゎ（小書き）
    {Row::Wa, Dan::A},    // U+308F わ
    {Row::Wa, Dan::I},    // U+3090 ゐ
    {Row::Wa, Dan::E},    // U+3091 ゑ
    {Row::Wa, Dan::O},    // U+3092 を
    {Row::None, Dan::None}, // U+3093 ん
    {Row::None, Dan::None}, // U+3094 ゔ
    {Row::None, Dan::None}, // U+3095 ゕ（行なし）
    {Row::None, Dan::None}, // U+3096 ゖ（行なし）
};

/*
{
  "責務": { "lookup": "文字をひらがなの表から引き、行と段の組を返す" },
  "処理": [
    "カタカナ（U+30A1〜U+30F6）なら 0x60 を引いて、ひらがなのコードポイントに換算する",
    "換算後の値がひらがな（U+3041〜U+3096）の範囲外なら、行なし・段なしを返す",
    "範囲内なら、コードポイントから添字を求めて表から組を取り出す"
  ],
  "引数": { "c": "判定する文字（UTF-32 のコードポイント）" },
  "戻り値": { "entry": "行と段の組。対象外の文字は Row::None と Dan::None の組" },
  "エラー": {},
  "補足": [
    "カタカナとひらがなの差は常に 0x60 である",
    "例外は投げず、範囲外の値でも添字を越えない"
  ]
}
*/
inline Entry lookup(char32_t c) noexcept {
    // カタカナの範囲なら、ひらがなの位置に換算する
    if (c >= U'\u30A1' && c <= U'\u30F6') {
        c = static_cast<char32_t>(c - 0x60);
    }
    // ひらがなの範囲（86 字）の外は対象外
    if (c < U'\u3041' || c > U'\u3096') {
        return Entry{Row::None, Dan::None};
    }
    // 表の添字は コードポイント - 0x3041
    return kHiraganaTable[static_cast<std::size_t>(c - U'\u3041')];
}

}  // namespace detail

/*
{
  "責務": { "row_of": "文字の行（Row）を返す。五十音以外は Row::None" },
  "処理": [
    "detail::lookup で表から行と段の組を引く",
    "行を返す"
  ],
  "引数": { "c": "判定する文字（ひらがな・カタカナの 1 字）" },
  "戻り値": { "row": "五十音の行。対象外は Row::None" },
  "エラー": {},
  "補足": [
    "ん・っ・ー・ゔ・ゝ・ゞ・濁点・半濁点・漢字・英数字・記号は Row::None",
    "濁音・半濁音は清音と同じ行を返す（が は Ka 行、ぱ は Ha 行）"
  ]
}
*/
inline Row row_of(char32_t c) noexcept {
    return detail::lookup(c).row;
}

/*
{
  "責務": { "dan_of": "文字の段（Dan）を返す。五十音以外は Dan::None" },
  "処理": [
    "detail::lookup で表から行と段の組を引く",
    "段を返す"
  ],
  "引数": { "c": "判定する文字（ひらがな・カタカナの 1 字）" },
  "戻り値": { "dan": "五十音の段。対象外は Dan::None" },
  "エラー": {},
  "補足": [
    "行が Row::None の文字は、段も必ず Dan::None になる",
    "ゐ は い段、ゑ は え段を返す"
  ]
}
*/
inline Dan dan_of(char32_t c) noexcept {
    return detail::lookup(c).dan;
}

/*
{
  "責務": { "is_gojuon": "文字が五十音（行がある文字）かを判定する" },
  "処理": [
    "row_of で行を求める",
    "行が Row::None でなければ true を返す"
  ],
  "引数": { "c": "判定する文字" },
  "戻り値": { "result": "五十音なら true、それ以外は false" },
  "エラー": {},
  "補足": ["小書きの仮名（ぁ・ゃ・ゎ など）と濁音・半濁音は五十音に含める"]
}
*/
inline bool is_gojuon(char32_t c) noexcept {
    return row_of(c) != Row::None;
}

}  // namespace kana_gojuon
