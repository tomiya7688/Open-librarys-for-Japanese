#pragma once

#include <cstddef>
#include <string>

namespace kana_width {

namespace detail {

// 半角カタカナの先頭 U+FF66（「ｦ」）
inline constexpr char32_t kHalfwidthKatakanaFirst = 0xFF66;
// 半角カタカナの末尾 U+FF9D（「ﾝ」）
inline constexpr char32_t kHalfwidthKatakanaLast = 0xFF9D;
// 半角の長音 U+FF70（「ｰ」）
inline constexpr char32_t kHalfwidthProlongedMark = 0xFF70;
// 半角の中点 U+FF65（「･」）
inline constexpr char32_t kHalfwidthMiddleDot = 0xFF65;
// 半角の濁点 U+FF9E（「ﾞ」）
inline constexpr char32_t kHalfwidthVoicedMark = 0xFF9E;
// 半角の半濁点 U+FF9F（「ﾟ」）
inline constexpr char32_t kHalfwidthSemiVoicedMark = 0xFF9F;
// 全角の長音 U+30FC（「ー」）。両方向で変換せず残す
inline constexpr char32_t kFullwidthProlongedMark = 0x30FC;
// 全角の中点 U+30FB（「・」）。両方向で変換せず残す
inline constexpr char32_t kFullwidthMiddleDot = 0x30FB;

/*
{
  "責務": { "kHalfToFullBase": "半角カタカナ U+FF66〜U+FF9D に対応する全角の基本文字（濁点なし）の表" },
  "処理": ["添字を コードポイント − U+FF66 として全角の基本文字を引く"],
  "フィールド": {
    "値": "添字に対応する全角カタカナのコードポイント（U+FF66 から順）"
  },
  "補足": [
    "長音 U+FF70（「ｰ」）は全角の長音 U+30FC へ変換する",
    "全角の長音 U+30FC は 1 対 1 の逆引きの対象外とする（変換せず残すため）"
  ]
}
*/
inline constexpr char32_t kHalfToFullBase[] = {
    0x30F2,  // ｦ → ヲ
    0x30A1,  // ｧ → ァ
    0x30A3,  // ｨ → ィ
    0x30A5,  // ｩ → ゥ
    0x30A7,  // ｪ → ェ
    0x30A9,  // ｫ → ォ
    0x30E3,  // ｬ → ャ
    0x30E5,  // ｭ → ュ
    0x30E7,  // ｮ → ョ
    0x30C3,  // ｯ → ッ
    0x30FC,  // ｰ → ー
    0x30A2,  // ｱ → ア
    0x30A4,  // ｲ → イ
    0x30A6,  // ｳ → ウ
    0x30A8,  // ｴ → エ
    0x30AA,  // ｵ → オ
    0x30AB,  // ｶ → カ
    0x30AD,  // ｷ → キ
    0x30AF,  // ｸ → ク
    0x30B1,  // ｹ → ケ
    0x30B3,  // ｺ → コ
    0x30B5,  // ｻ → サ
    0x30B7,  // ｼ → シ
    0x30B9,  // ｽ → ス
    0x30BB,  // ｾ → セ
    0x30BD,  // ｿ → ソ
    0x30BF,  // ﾀ → タ
    0x30C1,  // ﾁ → チ
    0x30C4,  // ﾂ → ツ
    0x30C6,  // ﾃ → テ
    0x30C8,  // ﾄ → ト
    0x30CA,  // ﾅ → ナ
    0x30CB,  // ﾆ → ニ
    0x30CC,  // ﾇ → ヌ
    0x30CD,  // ﾈ → ネ
    0x30CE,  // ﾉ → ノ
    0x30CF,  // ﾊ → ハ
    0x30D2,  // ﾋ → ヒ
    0x30D5,  // ﾌ → フ
    0x30D8,  // ﾍ → ヘ
    0x30DB,  // ﾎ → ホ
    0x30DE,  // ﾏ → マ
    0x30DF,  // ﾐ → ミ
    0x30E0,  // ﾑ → ム
    0x30E1,  // ﾒ → メ
    0x30E2,  // ﾓ → モ
    0x30E4,  // ﾔ → ヤ
    0x30E6,  // ﾕ → ユ
    0x30E8,  // ﾖ → ヨ
    0x30E9,  // ﾗ → ラ
    0x30EA,  // ﾘ → リ
    0x30EB,  // ﾙ → ル
    0x30EC,  // ﾚ → レ
    0x30ED,  // ﾛ → ロ
    0x30EF,  // ﾜ → ワ
    0x30F3,  // ﾝ → ン
};

// kHalfToFullBase の要素数
inline constexpr std::size_t kHalfToFullBaseSize =
    sizeof(kHalfToFullBase) / sizeof(kHalfToFullBase[0]);

static_assert(kHalfToFullBaseSize ==
                  static_cast<std::size_t>(kHalfwidthKatakanaLast - kHalfwidthKatakanaFirst) + 1,
              "半角カタカナの表の要素数は U+FF66〜U+FF9D の字数と一致する必要があります");

/*
{
  "責務": { "DakutenPair": "濁音・半濁音 1 字と、半角の基本の字・濁点（半濁点）の対応を保持する" },
  "フィールド": {
    "full": "全角の濁音・半濁音 1 字",
    "half_base": "基本の半角カタカナ",
    "mark": "結合する濁点 U+FF9E または半濁点 U+FF9F"
  },
  "補足": ["集成体のため、表の初期化に使う（処理や副作用は持たない）"]
}
*/
struct DakutenPair {
    // 全角の濁音・半濁音 1 字
    char32_t full;
    // 基本の半角カタカナ
    char32_t half_base;
    // 結合する濁点 U+FF9E または半濁点 U+FF9F
    char32_t mark;
};

/*
{
  "責務": { "kDakutenPairs": "濁音・半濁音と、半角の基本文字＋濁点（半濁点）の対応の表" },
  "処理": ["全角 1 字と（基本の半角文字、濁点または半濁点）を 1 組ずつ並べる"],
  "フィールド": {
    "full": "全角の濁音・半濁音",
    "half_base": "基本の半角カタカナ",
    "mark": "濁点 U+FF9E または半濁点 U+FF9F"
  },
  "補足": [
    "ヴ・ヷ・ヺ・ヸ・ヹ などの拡張を含む",
    "ハ行（ﾊﾋﾌﾍﾎ）だけ半濁点 U+FF9F と結合する"
  ]
}
*/
inline constexpr DakutenPair kDakutenPairs[] = {
    {0x30AC, 0xFF76, 0xFF9E},  // ガ ｶﾞ
    {0x30AE, 0xFF77, 0xFF9E},  // ギ ｷﾞ
    {0x30B0, 0xFF78, 0xFF9E},  // グ ｸﾞ
    {0x30B2, 0xFF79, 0xFF9E},  // ゲ ｹﾞ
    {0x30B4, 0xFF7A, 0xFF9E},  // ゴ ｺﾞ
    {0x30B6, 0xFF7B, 0xFF9E},  // ザ ｻﾞ
    {0x30B8, 0xFF7C, 0xFF9E},  // ジ ｼﾞ
    {0x30BA, 0xFF7D, 0xFF9E},  // ズ ｽﾞ
    {0x30BC, 0xFF7E, 0xFF9E},  // ゼ ｾﾞ
    {0x30BE, 0xFF7F, 0xFF9E},  // ゾ ｿﾞ
    {0x30C0, 0xFF80, 0xFF9E},  // ダ ﾀﾞ
    {0x30C2, 0xFF81, 0xFF9E},  // ヂ ﾁﾞ
    {0x30C5, 0xFF82, 0xFF9E},  // ヅ ﾂﾞ
    {0x30C7, 0xFF83, 0xFF9E},  // デ ﾃﾞ
    {0x30C9, 0xFF84, 0xFF9E},  // ド ﾄﾞ
    {0x30D0, 0xFF8A, 0xFF9E},  // バ ﾊﾞ
    {0x30D3, 0xFF8B, 0xFF9E},  // ビ ﾋﾞ
    {0x30D6, 0xFF8C, 0xFF9E},  // ブ ﾌﾞ
    {0x30D9, 0xFF8D, 0xFF9E},  // ベ ﾍﾞ
    {0x30DC, 0xFF8E, 0xFF9E},  // ボ ﾎﾞ
    {0x30F4, 0xFF73, 0xFF9E},  // ヴ ｳﾞ
    {0x30F7, 0xFF9C, 0xFF9E},  // ヷ ﾜﾞ
    {0x30FA, 0xFF66, 0xFF9E},  // ヺ ｦﾞ
    {0x30F8, 0xFF72, 0xFF9E},  // ヸ ｲﾞ
    {0x30F9, 0xFF74, 0xFF9E},  // ヹ ｴﾞ
    {0x30D1, 0xFF8A, 0xFF9F},  // パ ﾊﾟ
    {0x30D4, 0xFF8B, 0xFF9F},  // ピ ﾋﾟ
    {0x30D7, 0xFF8C, 0xFF9F},  // プ ﾌﾟ
    {0x30DA, 0xFF8D, 0xFF9F},  // ペ ﾍﾟ
    {0x30DD, 0xFF8E, 0xFF9F},  // ポ ﾎﾟ
};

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

/*
{
  "責務": { "halfwidth_char_to_full": "半角カタカナ 1 字（基本の字）を全角にする" },
  "処理": [
    "半角の中点 U+FF65 なら全角の中点 U+30FB にする",
    "半角カタカナの範囲なら表から全角の基本の字を引く",
    "それ以外（濁点・半濁点・対象外）はそのまま返す"
  ],
  "引数": { "cp": "変換する半角のコードポイント（濁点・半濁点は結合しない）" },
  "戻り値": { "char32_t": "全角にしたコードポイント。対象外は cp のまま" },
  "エラー": {},
  "補足": ["例外は投げない（noexcept）"]
}
*/
inline char32_t halfwidth_char_to_full(char32_t cp) noexcept {
    // 半角の中点は全角の中点にする
    if (cp == kHalfwidthMiddleDot) {
        return kFullwidthMiddleDot;
    }
    // 半角カタカナの範囲なら表から全角の基本の字を引く
    if (in_range(cp, kHalfwidthKatakanaFirst, kHalfwidthKatakanaLast)) {
        return kHalfToFullBase[static_cast<std::size_t>(cp - kHalfwidthKatakanaFirst)];
    }
    // 対象外（濁点・半濁点・ひらがなど）はそのまま残す
    return cp;
}

/*
{
  "責務": { "fullwidth_char_to_halfwidth": "全角カタカナの基本の 1 字を半角にする" },
  "処理": [
    "長音 U+30FC と中点 U+30FB なら変換せず false を返す",
    "表を先頭から調べ、一致した字を半角にする"
  ],
  "引数": {
    "cp": "変換する全角のコードポイント（濁音・半濁音は含まない）",
    "half": "半角にした結果（一致したときだけ書き込む）"
  },
  "戻り値": { "bool": "半角にできたら true。対象外は false" },
  "副作用": { "half": "変換できたときだけ半角のコードポイントを書き込む" },
  "エラー": {},
  "補足": [
    "例外は投げない（noexcept）",
    "濁音・半濁音は find_dakuten_by_fullwidth で別に扱う"
  ]
}
*/
inline bool fullwidth_char_to_halfwidth(char32_t cp, char32_t& half) noexcept {
    // 長音と中点は両方向で変換せず残す
    if (cp == kFullwidthProlongedMark || cp == kFullwidthMiddleDot) {
        return false;
    }
    // 表を先頭から調べ、一致した添字から半角の字を求める
    for (std::size_t i = 0; i < kHalfToFullBaseSize; ++i) {
        if (kHalfToFullBase[i] == cp) {
            half = kHalfwidthKatakanaFirst + static_cast<char32_t>(i);
            return true;
        }
    }
    // 表に無い字は対象外
    return false;
}

/*
{
  "責務": { "find_dakuten_by_halfwidth": "半角の基本の字と濁点・半濁点の組から、全角の濁音・半濁音を探す" },
  "処理": [
    "表の各組について、基本の字と濁点・半濁点の両方が一致するか調べる",
    "一致した組の全角の字を書き込む"
  ],
  "引数": {
    "half_base": "半角の基本の字",
    "mark": "続く濁点 U+FF9E または半濁点 U+FF9F",
    "full": "見つかった全角の濁音・半濁音（一致したときだけ書き込む）"
  },
  "戻り値": { "bool": "組が見つかったら true" },
  "副作用": { "full": "見つかったときだけ全角の字を書き込む" },
  "エラー": {},
  "補足": ["例外は投げない（noexcept）"]
}
*/
inline bool find_dakuten_by_halfwidth(char32_t half_base, char32_t mark, char32_t& full) noexcept {
    // 表の組を順に調べる
    for (const DakutenPair& pair : kDakutenPairs) {
        if (pair.half_base == half_base && pair.mark == mark) {
            full = pair.full;
            return true;
        }
    }
    // 結合できない組は見つからない
    return false;
}

/*
{
  "責務": { "find_dakuten_by_fullwidth": "全角の濁音・半濁音 1 字を、半角の基本の字と濁点・半濁点に分ける" },
  "処理": [
    "表を先頭から調べ、全角の字が一致する組を探す",
    "一致した組の基本の字と濁点・半濁点を書き込む"
  ],
  "引数": {
    "full": "変換する全角のコードポイント",
    "half_base": "分けた半角の基本の字（一致したときだけ書き込む）",
    "mark": "分けた濁点 U+FF9E または半濁点 U+FF9F（一致したときだけ書き込む）"
  },
  "戻り値": { "bool": "濁音・半濁音なら true。対象外は false" },
  "副作用": { "half_base": "一致したときだけ書き込む", "mark": "一致したときだけ書き込む" },
  "エラー": {},
  "補足": ["例外は投げない（noexcept）"]
}
*/
inline bool find_dakuten_by_fullwidth(char32_t full, char32_t& half_base, char32_t& mark) noexcept {
    // 表の組を順に調べる
    for (const DakutenPair& pair : kDakutenPairs) {
        if (pair.full == full) {
            half_base = pair.half_base;
            mark = pair.mark;
            return true;
        }
    }
    // 濁音・半濁音でなければ対象外
    return false;
}

}  // namespace detail

/*
{
  "責務": { "to_fullwidth_kana": "半角カタカナを全角にした新しい文字列を返す" },
  "処理": [
    "先頭から 1 文字ずつ読む",
    "次の文字が濁点 U+FF9E または半濁点 U+FF9F で、組が表にあれば 2 文字を 1 文字の全角にする",
    "それ以外は 1 文字ずつ全角にする（結合できない濁点・半濁点は残す）",
    "結果を新しい文字列として返す"
  ],
  "引数": { "s": "変換元の文字列（変更しない）" },
  "戻り値": { "std::u32string": "半角カタカナを全角にした新しい文字列" },
  "エラー": {},
  "補足": [
    "メモリ確保に失敗すると std::bad_alloc を投げることがある（変換そのものは例外を投げない）",
    "ひらがな・漢字・英数字・長音 U+30FC・中点 U+30FB などの対象外の文字はそのまま残す",
    "半角の長音 U+FF70 と半角の中点 U+FF65 は全角の長音・中点へ変換する"
  ]
}
*/
inline std::u32string to_fullwidth_kana(const std::u32string& s) {
    // 結果の文字列を用意する（長さは入力以下になる）
    std::u32string result;
    result.reserve(s.size());

    // 先頭から 1 文字ずつ読む
    std::size_t i = 0;
    while (i < s.size()) {
        // 次の文字が濁点・半濁点なら結合を試す
        if (i + 1 < s.size()) {
            char32_t full = 0;
            if (detail::find_dakuten_by_halfwidth(s[i], s[i + 1], full)) {
                result.push_back(full);
                i += 2;
                continue;
            }
        }
        // 結合できなければ 1 文字だけ全角にする（濁点・半濁点はそのまま残る）
        result.push_back(detail::halfwidth_char_to_full(s[i]));
        ++i;
    }
    return result;
}

/*
{
  "責務": { "to_halfwidth_kana": "全角カタカナを半角にした新しい文字列を返す" },
  "処理": [
    "先頭から 1 文字ずつ読む",
    "濁音・半濁音なら、基本の半角文字と濁点・半濁点の 2 文字にする",
    "基本の字なら半角の 1 文字にする",
    "それ以外（長音・中点・ひらがな・漢字・英数字など）はそのまま残す",
    "結果を新しい文字列として返す"
  ],
  "引数": { "s": "変換元の文字列（変更しない）" },
  "戻り値": { "std::u32string": "全角カタカナを半角にした新しい文字列" },
  "エラー": {},
  "補足": [
    "メモリ確保に失敗すると std::bad_alloc を投げることがある（変換そのものは例外を投げない）",
    "全角の長音 U+30FC と中点 U+30FB は変換せず残す"
  ]
}
*/
inline std::u32string to_halfwidth_kana(const std::u32string& s) {
    // 結果の文字列を用意する（濁音・半濁音は 2 文字に増えることがある）
    std::u32string result;
    result.reserve(s.size());

    // 先頭から 1 文字ずつ読む
    for (const char32_t cp : s) {
        // 濁音・半濁音は基本の字と濁点・半濁点の 2 文字に分ける
        char32_t half_base = 0;
        char32_t mark = 0;
        if (detail::find_dakuten_by_fullwidth(cp, half_base, mark)) {
            result.push_back(half_base);
            result.push_back(mark);
            continue;
        }
        // 基本の字は半角の 1 文字にする
        char32_t half = 0;
        if (detail::fullwidth_char_to_halfwidth(cp, half)) {
            result.push_back(half);
            continue;
        }
        // 対象外はそのまま残す
        result.push_back(cp);
    }
    return result;
}

}  // namespace kana_width
