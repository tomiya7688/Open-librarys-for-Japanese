#include "width_convert.hpp"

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
  "責務": { "expect_cp": "コードポイントが期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "値が一致しなければ失敗数を増やし、実際の値と期待値を表示する"
  ],
  "引数": {
    "actual": "実際のコードポイント",
    "expected": "期待するコードポイント",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_cp(char32_t actual, char32_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual U+%04X, expected U+%04X)\n", label,
                     static_cast<unsigned int>(actual),
                     static_cast<unsigned int>(expected));
    }
}

/*
{
  "責務": { "expect_str": "文字列が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "文字列が一致しなければ失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "actual": "実際の文字列",
    "expected": "期待する文字列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_str(const std::u32string& actual, const std::u32string& expected,
                const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label);
    }
}

}  // namespace

int main() {
    namespace wc = width_convert;

    // 半角から全角への境目（U+0021 と U+007E）
    expect_cp(wc::to_fullwidth(0x0021), 0xFF01, "半角 ! の先頭 U+0021 は全角 U+FF01");
    expect_cp(wc::to_fullwidth(0x007E), 0xFF5E, "半角 ~ の末尾 U+007E は全角 U+FF5E");

    // 半角から全角への範囲の外側（U+0020 は空白、U+007F は対象外）
    expect_cp(wc::to_fullwidth(0x007F), 0x007F, "U+007F（DEL）は変換しない");
    expect_cp(wc::to_fullwidth(0x001F), 0x001F, "U+001F（制御文字）は変換しない");

    // 全角から半角への境目（U+FF01 と U+FF5E）
    expect_cp(wc::to_halfwidth(0xFF01), 0x0021, "全角 ！の先頭 U+FF01 は半角 U+0021");
    expect_cp(wc::to_halfwidth(0xFF5E), 0x007E, "全角 ～ の末尾 U+FF5E は半角 U+007E");

    // 全角から半角への範囲の外側（U+FF00 と U+FF5F は対象外）
    expect_cp(wc::to_halfwidth(0xFF00), 0xFF00, "U+FF00 は変換しない");
    expect_cp(wc::to_halfwidth(0xFF5F), 0xFF5F, "U+FF5F は変換しない");

    // 空白の対応（半角 U+0020 と全角 U+3000）
    expect_cp(wc::to_fullwidth(0x0020), 0x3000, "半角空白 U+0020 は全角空白 U+3000");
    expect_cp(wc::to_halfwidth(0x3000), 0x0020, "全角空白 U+3000 は半角空白 U+0020");

    // 対象外（カタカナ・半角カタカナ・漢字・ひらがな）はそのまま残す
    expect_cp(wc::to_fullwidth(U'ア'), U'ア', "全角化: カタカナ U+30A2 は変換しない");
    expect_cp(wc::to_halfwidth(U'ア'), U'ア', "半角化: カタカナ U+30A2 は変換しない");
    expect_cp(wc::to_fullwidth(0xFF71), 0xFF71, "全角化: 半角カタカナ U+FF71 は変換しない");
    expect_cp(wc::to_halfwidth(0xFF71), 0xFF71, "半角化: 半角カタカナ U+FF71 は変換しない");
    expect_cp(wc::to_fullwidth(U'日'), U'日', "全角化: 漢字 U+65E5 は変換しない");
    expect_cp(wc::to_halfwidth(U'日'), U'日', "半角化: 漢字 U+65E5 は変換しない");
    expect_cp(wc::to_fullwidth(U'あ'), U'あ', "全角化: ひらがな U+3042 は変換しない");
    expect_cp(wc::to_halfwidth(U'あ'), U'あ', "半角化: ひらがな U+3042 は変換しない");

    // 半角の英数記号を全角にする（代表例）
    expect_cp(wc::to_fullwidth(U'A'), U'Ａ', "全角化: A は Ａ");
    expect_cp(wc::to_fullwidth(U'z'), U'ｚ', "全角化: z は ｚ");
    expect_cp(wc::to_fullwidth(U'0'), U'０', "全角化: 0 は ０");
    expect_cp(wc::to_fullwidth(U'!'), U'！', "全角化: ! は ！");

    // 往復（全角→半角→全角）で元に戻る（対象範囲内の全角）
    bool roundtrip_ok = true;
    for (char32_t cp = 0xFF01; cp <= 0xFF5E; ++cp) {
        if (wc::to_fullwidth(wc::to_halfwidth(cp)) != cp) {
            roundtrip_ok = false;
        }
    }
    expect_true(roundtrip_ok, "往復: U+FF01〜U+FF5E は全角→半角→全角で元に戻る");

    // 往復（半角→全角→半角）で元に戻る（対象範囲内の半角）
    roundtrip_ok = true;
    for (char32_t cp = 0x0021; cp <= 0x007E; ++cp) {
        if (wc::to_halfwidth(wc::to_fullwidth(cp)) != cp) {
            roundtrip_ok = false;
        }
    }
    expect_true(roundtrip_ok, "往復: U+0021〜U+007E は半角→全角→半角で元に戻る");

    // 空白の往復
    expect_cp(wc::to_halfwidth(wc::to_fullwidth(0x0020)), 0x0020, "往復: 半角空白は元に戻る");
    expect_cp(wc::to_fullwidth(wc::to_halfwidth(0x3000)), 0x3000, "往復: 全角空白は元に戻る");

    // 文字列版: 全体を全角にする
    expect_str(wc::to_fullwidth(U"Hello, World! 123"),
               U"Ｈｅｌｌｏ，　Ｗｏｒｌｄ！　１２３",
               "文字列版 to_fullwidth: 英数記号と空白を全角にする");

    // 文字列版: 全体を半角にする
    expect_str(wc::to_halfwidth(U"Ｈｅｌｌｏ，　Ｗｏｒｌｄ！　１２３"),
               U"Hello, World! 123",
               "文字列版 to_halfwidth: 英数記号と空白を半角にする");

    // 文字列版: 対象外の文字はそのまま残る
    expect_str(wc::to_fullwidth(U"カタカナｱ漢字 abc"),
               U"カタカナｱ漢字　ａｂｃ",
               "文字列版 to_fullwidth: カタカナ・半角カタカナ・漢字は残る");
    expect_str(wc::to_halfwidth(U"カタカナｱ漢字　ＡＢＣ"),
               U"カタカナｱ漢字 ABC",
               "文字列版 to_halfwidth: カタカナ・半角カタカナ・漢字は残る");

    // 文字列版: 空文字列は空のまま
    expect_str(wc::to_fullwidth(U""), U"", "文字列版 to_fullwidth: 空文字列");
    expect_str(wc::to_halfwidth(U""), U"", "文字列版 to_halfwidth: 空文字列");

    if (g_failures != 0) {
        std::fprintf(stderr, "width_convert_test: %d 件中 %d 件が失敗\n", g_checks,
                     g_failures);
        return 1;
    }
    std::printf("width_convert_test: %d 件すべて OK\n", g_checks);
    return 0;
}
