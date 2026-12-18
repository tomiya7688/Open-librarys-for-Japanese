#include "utf8_text.hpp"

#include <cstdio>
#include <string>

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
  "責務": { "expect_eq": "期待値と実際の値が等しいことを検査する" },
  "処理": [
    "検査数を1増やす",
    "値が一致しなければ失敗数を増やし、期待値と実際の値を表示する"
  ],
  "引数": {
    "actual": "実際の値",
    "expected": "期待する値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_eq(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual=%zu, expected=%zu)\n",
                     label, actual, expected);
    }
}

}  // namespace

/*
{
  "責務": { "main": "utf8_text の文字数・表示幅・全角判定と不正な UTF-8 の扱いを検査する" },
  "処理": [
    "ASCII・ひらがな・漢字・全角記号・半角カタカナの文字数と表示幅を検証する",
    "全角判定の境界（範囲の内と外）を検証する",
    "不正な UTF-8 が例外を投げず、1バイト1文字として数えられることを検証する",
    "結果を表示し、失敗があれば非ゼロを返す"
  ],
  "引数": {},
  "戻り値": { "int": "全件成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "検査件数と結果を表示する" },
  "エラー": { "検査失敗": "期待と異なる結果があった場合に標準エラーへ表示し、1 を返す" }
}
*/
int main() {
    namespace u = olj::utf8_text;

    // ASCII：1バイト1文字で、表示幅も1
    expect_eq(u::count_codepoints(""), 0, "空文字列の文字数");
    expect_eq(u::display_width(""), 0, "空文字列の表示幅");
    expect_eq(u::count_codepoints("abc"), 3, "ASCII の文字数");
    expect_eq(u::display_width("abc"), 3, "ASCII の表示幅");
    expect_eq(u::display_width("a b-1"), 5, "ASCII の空白・記号を含む表示幅");

    // ひらがな：3バイトで1文字、表示幅は2
    expect_eq(u::count_codepoints("あいうえお"), 5, "ひらがなの文字数");
    expect_eq(u::display_width("あいうえお"), 10, "ひらがなの表示幅");

    // カタカナ：長音記号（ー）を含めて全角
    expect_eq(u::count_codepoints("カタカナー"), 5, "カタカナの文字数");
    expect_eq(u::display_width("カタカナー"), 10, "カタカナの表示幅");

    // 漢字：CJK 統合漢字は全角
    expect_eq(u::count_codepoints("日本語"), 3, "漢字の文字数");
    expect_eq(u::display_width("日本語"), 6, "漢字の表示幅");

    // 混在：ASCII と全角が混ざった文字列
    expect_eq(u::count_codepoints("CとC++言語"), 7, "混在文字列の文字数");
    expect_eq(u::display_width("CとC++言語"), 1 + 2 + 3 + 4, "混在文字列の表示幅");

    // 全角記号・全角英数（U+FF01〜U+FF60）
    expect_eq(u::count_codepoints("ＡＢＣ！？"), 5, "全角英数・記号の文字数");
    expect_eq(u::display_width("ＡＢＣ！？"), 10, "全角英数・記号の表示幅");

    // 句読点・中黒・長音など CJK 記号（U+3000 を含む）
    expect_eq(u::display_width("、。「」"), 8, "CJK 記号の表示幅");
    expect_eq(u::display_width("\xE3\x80\x80"), 2, "全角スペース（U+3000）の表示幅");

    // 半角カタカナ（U+FF61〜U+FF9F）は半角として 1
    expect_eq(u::display_width("\xEF\xBD\xB1"), 1, "半角カタカナの表示幅");

    // 全角判定の境界
    expect_true(!u::is_fullwidth(U'A'), "is_fullwidth: ASCII は半角");
    expect_true(!u::is_fullwidth(0xFF60 + 1), "is_fullwidth: U+FF61 は半角");
    expect_true(u::is_fullwidth(U'あ'), "is_fullwidth: ひらがなは全角");
    expect_true(u::is_fullwidth(U'ア'), "is_fullwidth: カタカナは全角");
    expect_true(u::is_fullwidth(U'日'), "is_fullwidth: 漢字は全角");
    expect_true(u::is_fullwidth(U'한'), "is_fullwidth: ハングルは全角");
    expect_true(u::is_fullwidth(0xFF01), "is_fullwidth: U+FF01 は全角");
    expect_true(u::is_fullwidth(0xFF60), "is_fullwidth: U+FF60 は全角");

    // 不正な UTF-8：例外を投げず、1バイトを1文字・幅1として数える
    // 単独の続きバイト（10xxxxxx）
    expect_eq(u::count_codepoints("\x80"), 1, "単独の続きバイトの文字数");
    expect_eq(u::display_width("\x80"), 1, "単独の続きバイトの表示幅");

    // 途中で切れたマルチバイト（あ の先頭2バイトだけ）
    const std::string truncated = std::string("\xE3\x81", 2);
    expect_eq(u::count_codepoints(truncated), 2, "途中で切れた文字の文字数");
    expect_eq(u::display_width(truncated), 2, "途中で切れた文字の表示幅");

    // 不正な先頭バイト（0xFF）と、続きが不足した文字の混在
    const std::string mixed = std::string("a\xFF") + "あ" + std::string("\xE3", 1);
    expect_eq(u::count_codepoints(mixed), 4, "不正バイトを含む文字数");
    expect_eq(u::display_width(mixed), 1 + 1 + 2 + 1, "不正バイトを含む表示幅");

    // 最短符号化でない（過長）2バイト列 C0 80 は不正として 2 文字
    const std::string overlong = std::string("\xC0\x80", 2);
    expect_eq(u::count_codepoints(overlong), 2, "過長符号化の文字数");

    // サロゲート（U+D800）を UTF-8 で符号化した列は不正として 3 文字
    const std::string surrogate = std::string("\xED\xA0\x80", 3);
    expect_eq(u::count_codepoints(surrogate), 3, "サロゲートの文字数");

    if (g_failures != 0) {
        std::fprintf(stderr, "utf8_text_test: %d 件中 %d 件が失敗\n",
                     g_checks, g_failures);
        return 1;
    }
    std::printf("utf8_text_test: %d 件すべて OK\n", g_checks);
    return 0;
}
