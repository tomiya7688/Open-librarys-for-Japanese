#include "char_class.hpp"

#include <cstdio>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_true": "条件が真であることを検査し、偽なら失敗として記録する" },
  "処理": [
    "検査数を1増やす",
    "条件が偽なら失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_true(bool ok, const char* label) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label);
    }
}

/*
{
  "責務": { "expect_class": "文字の種類が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "種類が一致しなければ失敗数を増やし、実際の値と期待値を表示する"
  ],
  "引数": {
    "actual": "実際の文字の種類",
    "expected": "期待する文字の種類",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_class(char_class::CharClass actual, char_class::CharClass expected,
                  const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual=%d, expected=%d)\n", label,
                     static_cast<int>(actual), static_cast<int>(expected));
    }
}

}  // namespace

/*
{
  "責務": { "main": "char_class の種類判定と範囲の境目を検査する" },
  "処理": [
    "ASCII・ひらがな・カタカナ・半角カタカナ・漢字・全角英数記号の範囲の先頭と末尾を検証する",
    "「ー」「・」がカタカナになることを検証する",
    "範囲の外側の値が Other になることを検証する",
    "U+10FFFF を超える値が Other になることを検証する",
    "is_* 関数が classify と一致することを検証する",
    "結果を表示し、失敗があれば非ゼロを返す"
  ],
  "引数": {},
  "戻り値": { "int": "全件成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "検査件数と結果を表示する" },
  "エラー": { "検査失敗": "期待と異なる結果があった場合に標準エラーへ表示し、1 を返す" }
}
*/
int main() {
    namespace cc = char_class;
    using cc::CharClass;

    // ASCII（U+0021〜U+007E）
    expect_class(cc::classify(0x0021), CharClass::Ascii, "ASCII の先頭 U+0021");
    expect_class(cc::classify(0x007E), CharClass::Ascii, "ASCII の末尾 U+007E");
    expect_class(cc::classify(0x0020), CharClass::Other, "空白 U+0020 は Other");
    expect_class(cc::classify(0x007F), CharClass::Other, "DEL U+007F は Other");

    // ひらがな（U+3040〜U+309F）
    expect_class(cc::classify(0x3040), CharClass::Hiragana, "ひらがなの先頭 U+3040");
    expect_class(cc::classify(0x309F), CharClass::Hiragana, "ひらがなの末尾 U+309F");
    expect_class(cc::classify(0x303F), CharClass::Other, "ひらがなの直前 U+303F は Other");

    // カタカナ（U+30A0〜U+30FF）
    expect_class(cc::classify(0x30A0), CharClass::Katakana, "カタカナの先頭 U+30A0");
    expect_class(cc::classify(0x30FF), CharClass::Katakana, "カタカナの末尾 U+30FF");
    expect_class(cc::classify(0x3100), CharClass::Other, "カタカナの直後 U+3100 は Other");

    // 「・」（U+30FB）と「ー」（U+30FC）はカタカナ
    expect_class(cc::classify(U'・'), CharClass::Katakana, "中黒「・」はカタカナ");
    expect_class(cc::classify(U'ー'), CharClass::Katakana, "長音記号「ー」はカタカナ");

    // 半角カタカナ（U+FF65〜U+FF9F）
    expect_class(cc::classify(0xFF65), CharClass::HalfwidthKatakana, "半角カタカナの先頭 U+FF65");
    expect_class(cc::classify(0xFF9F), CharClass::HalfwidthKatakana, "半角カタカナの末尾 U+FF9F");
    expect_class(cc::classify(0xFF64), CharClass::Other, "半角カタカナの直前 U+FF64 は Other");
    expect_class(cc::classify(0xFFA0), CharClass::Other, "半角カタカナの直後 U+FFA0 は Other");

    // CJK 統合漢字（U+4E00〜U+9FFF）
    expect_class(cc::classify(0x4E00), CharClass::Kanji, "CJK 統合漢字の先頭 U+4E00");
    expect_class(cc::classify(0x9FFF), CharClass::Kanji, "CJK 統合漢字の末尾 U+9FFF");
    expect_class(cc::classify(0x4DFF), CharClass::Other, "統合漢字の直前 U+4DFF は Other");
    expect_class(cc::classify(0xA000), CharClass::Other, "統合漢字の直後 U+A000 は Other");

    // CJK 拡張 A（U+3400〜U+4DBF）は漢字
    expect_class(cc::classify(0x3400), CharClass::Kanji, "CJK 拡張 A の先頭 U+3400");
    expect_class(cc::classify(0x4DBF), CharClass::Kanji, "CJK 拡張 A の末尾 U+4DBF");
    expect_class(cc::classify(0x33FF), CharClass::Other, "拡張 A の直前 U+33FF は Other");
    expect_class(cc::classify(0x4DC0), CharClass::Other, "拡張 A の直後 U+4DC0 は Other");

    // 全角英数記号（U+FF01〜U+FF5E）
    expect_class(cc::classify(0xFF01), CharClass::FullwidthAscii, "全角英数記号の先頭 U+FF01");
    expect_class(cc::classify(0xFF5E), CharClass::FullwidthAscii, "全角英数記号の末尾 U+FF5E");
    expect_class(cc::classify(0xFF00), CharClass::Other, "全角英数記号の直前 U+FF00 は Other");
    expect_class(cc::classify(0xFF5F), CharClass::Other, "全角英数記号の直後 U+FF5F は Other");

    // 全角スペース（U+3000）は範囲外として Other
    expect_class(cc::classify(0x3000), CharClass::Other, "全角スペース U+3000 は Other");

    // 範囲外（U+10FFFF を超える値）は Other
    expect_class(cc::classify(0x10FFFF), CharClass::Other, "U+10FFFF は Other");
    expect_class(cc::classify(0x110000), CharClass::Other, "U+110000 は Other");
    expect_class(cc::classify(0xFFFFFFFF), CharClass::Other, "最大値 0xFFFFFFFF は Other");

    // どの範囲にも含まれない文字は Other
    expect_class(cc::classify(U'😀'), CharClass::Other, "絵文字は Other");

    // is_* 関数は classify と一致する
    expect_true(cc::is_hiragana(U'あ'), "is_hiragana: ひらがなは true");
    expect_true(!cc::is_hiragana(U'ア'), "is_hiragana: カタカナは false");
    expect_true(!cc::is_hiragana(U'ー'), "is_hiragana: 長音記号は false");
    expect_true(cc::is_katakana(U'ア'), "is_katakana: カタカナは true");
    expect_true(cc::is_katakana(U'ー'), "is_katakana: 長音記号は true");
    expect_true(cc::is_katakana(U'・'), "is_katakana: 中黒は true");
    expect_true(cc::is_katakana(0xFF71), "is_katakana: 半角カタカナは true");
    expect_true(!cc::is_katakana(U'あ'), "is_katakana: ひらがなは false");
    expect_true(cc::is_kanji(U'日'), "is_kanji: 漢字は true");
    expect_true(cc::is_kanji(0x3400), "is_kanji: CJK 拡張 A は true");
    expect_true(!cc::is_kanji(U'あ'), "is_kanji: ひらがなは false");
    expect_true(cc::is_fullwidth_ascii(U'Ａ'), "is_fullwidth_ascii: 全角英字は true");
    expect_true(cc::is_fullwidth_ascii(0xFF01), "is_fullwidth_ascii: U+FF01 は true");
    expect_true(!cc::is_fullwidth_ascii(U'A'), "is_fullwidth_ascii: 半角英字は false");
    expect_true(!cc::is_fullwidth_ascii(0x3000), "is_fullwidth_ascii: 全角スペースは false");

    if (g_failures != 0) {
        std::fprintf(stderr, "char_class_test: %d 件中 %d 件が失敗\n",
                     g_checks, g_failures);
        return 1;
    }
    std::printf("char_class_test: %d 件すべて OK\n", g_checks);
    return 0;
}
