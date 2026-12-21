#include "jp_eaw_width.hpp"

#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>
#include <type_traits>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_size": "表示幅の値が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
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
  },
  "エラー": {},
  "補足": []
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s: actual=%zu expected=%zu\n", label, actual, expected);
    }
}

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "条件が偽なら失敗数を増やし、標準エラーに検査名を表示する"
  ],
  "引数": {
    "condition": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_true(bool condition, const char* label) {
    ++g_checks;
    if (!condition) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label);
    }
}

/*
{
  "責務": { "test_ascii_is_width_one": "ASCII の印字可能文字が幅 1 になることを検査する" },
  "処理": [
    "U+0020〜U+007E の各文字について char_width を呼ぶ",
    "どの文字も幅 1 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_ascii_is_width_one() {
    // 印字可能な ASCII を 1 文字ずつ検査する
    for (char32_t cp = 0x20; cp <= 0x7E; ++cp) {
        expect_size(jp_eaw_width::char_width(cp, false), 1, "ascii width 1 (false)");
        expect_size(jp_eaw_width::char_width(cp, true), 1, "ascii width 1 (true)");
    }
}

/*
{
  "責務": { "test_wide_chars": "かな・漢字が幅 2 になることを検査する" },
  "処理": [
    "「あ」（U+3042）と「漢」（U+6F22）について char_width を呼ぶ",
    "どちらも幅 2 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_wide_chars() {
    // ひらがな「あ」は全角
    expect_size(jp_eaw_width::char_width(0x3042, false), 2, "hiragana a is wide");
    // 漢字「漢」は全角
    expect_size(jp_eaw_width::char_width(0x6F22, false), 2, "kanji kan is wide");
    // 曖昧幅の指定に関係なく全角のまま
    expect_size(jp_eaw_width::char_width(0x6F22, true), 2, "kanji kan is wide (ambiguous_wide)");
}

/*
{
  "責務": { "test_combining_is_zero": "結合文字と幅 0 の文字が幅 0 になることを検査する" },
  "処理": [
    "結合文字 U+0301 について char_width を呼ぶ",
    "ゼロ幅スペース U+200B と ZWJ U+200D も検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_combining_is_zero() {
    // 結合文字「結合アキュート」は幅 0
    expect_size(jp_eaw_width::char_width(0x0301, false), 0, "combining acute is zero");
    expect_size(jp_eaw_width::char_width(0x0301, true), 0, "combining acute is zero (ambiguous_wide)");
    // ゼロ幅スペースは幅 0
    expect_size(jp_eaw_width::char_width(0x200B, false), 0, "zero width space is zero");
    // ZWJ は幅 0
    expect_size(jp_eaw_width::char_width(0x200D, false), 0, "zwj is zero");
}

/*
{
  "責務": { "test_ambiguous_switch": "曖昧幅の文字が ambiguous_wide で 1 と 2 に切り替わることを検査する" },
  "処理": [
    "ギリシャ文字 α（U+03B1）を ambiguous_wide が false で検査し、幅 1 であることを確かめる",
    "同じ文字を ambiguous_wide が true で検査し、幅 2 であることを確かめる",
    "範囲の両端（U+0391、U+03C9）も同じ規則で検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_ambiguous_switch() {
    // α は曖昧幅。false なら 1、true なら 2
    expect_size(jp_eaw_width::char_width(0x03B1, false), 1, "alpha is 1 when not ambiguous_wide");
    expect_size(jp_eaw_width::char_width(0x03B1, true), 2, "alpha is 2 when ambiguous_wide");
    // 曖昧幅の範囲の両端
    expect_size(jp_eaw_width::char_width(0x0391, false), 1, "Greek capital alpha is 1");
    expect_size(jp_eaw_width::char_width(0x0391, true), 2, "Greek capital alpha is 2");
    expect_size(jp_eaw_width::char_width(0x03C9, false), 1, "omega is 1");
    expect_size(jp_eaw_width::char_width(0x03C9, true), 2, "omega is 2");
}

/*
{
  "責務": { "test_text_width_sum": "text_width が文字列の幅の合計を返すことを検査する" },
  "処理": [
    "ASCII・全角・結合文字・曖昧幅を含む文字列の合計を検査する",
    "空文字列の幅が 0 であることを確かめる",
    "ambiguous_wide の切り替えで合計が変わることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_text_width_sum() {
    // 空文字列は幅 0
    expect_size(jp_eaw_width::text_width("", false), 0, "empty string is 0");
    // ASCII の 3 文字は幅 3
    expect_size(jp_eaw_width::text_width("abc", false), 3, "abc is 3");
    // 「あ」（2）と「漢」（2）と「a」（1）で 5
    expect_size(jp_eaw_width::text_width("あ漢a", false), 5, "mixed ascii and wide is 5");
    // 「a」（1）と「e」（1）と結合文字 U+0301（0）で 2
    expect_size(jp_eaw_width::text_width("a\xCC\x81" "e", false), 2, "combining adds 0");
    // 「α」（曖昧幅）を含む文字列は、ambiguous_wide で合計が変わる
    const std::string alpha_text = "aα";
    expect_size(jp_eaw_width::text_width(alpha_text, false), 2, "a+alpha (false) is 2");
    expect_size(jp_eaw_width::text_width(alpha_text, true), 3, "a+alpha (true) is 3");
    // 全角 2 文字と ASCII 2 文字は 6
    expect_size(jp_eaw_width::text_width("あいab", false), 6, "aiab is 6");
    // 文字列ビューで渡しても同じ結果になる
    const std::string_view view = "あab";
    expect_size(jp_eaw_width::text_width(view, false), 4, "string_view is 4");
}

/*
{
  "責務": { "test_out_of_range_is_one": "0x10FFFF を超える値が幅 1 になり、例外にならないことを検査する" },
  "処理": [
    "0x10FFFF（Unicode の上限）と 0x110000 について char_width を呼ぶ",
    "char32_t の最大値についても呼ぶ",
    "例外を投げないこと（noexcept）を型の性質として確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_out_of_range_is_one() {
    // Unicode の上限（有効な値。幅表に無いので 1）
    expect_size(jp_eaw_width::char_width(0x10FFFF, false), 1, "U+10FFFF is 1");
    // 上限を超える値は幅 1
    expect_size(jp_eaw_width::char_width(0x110000, false), 1, "0x110000 is 1");
    expect_size(jp_eaw_width::char_width(0x110000, true), 1, "0x110000 is 1 (ambiguous_wide)");
    // char32_t の最大値も幅 1
    expect_size(jp_eaw_width::char_width(static_cast<char32_t>(0xFFFFFFFFu), false), 1, "char32_t max is 1");

    // noexcept であることを型の性質として確かめる
    static_assert(noexcept(jp_eaw_width::char_width(U'a', false)), "char_width must be noexcept");
    expect_true(noexcept(jp_eaw_width::char_width(U'a', false)), "char_width is noexcept");
}

/*
{
  "責務": { "test_invalid_utf8_is_one_per_byte": "不正な UTF-8 のバイトが幅 1 として数えられることを検査する" },
  "処理": [
    "続きバイトだけの文字列を検査する",
    "途中で切れた 3 バイト文字を検査する",
    "過剰な長さの符号化、サロゲート、上限超えを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外が出ないことも同時に確かめる（投げれば検査が中断する）"]
}
*/
void test_invalid_utf8_is_one_per_byte() {
    // 続きバイトだけの文字列は、バイトごとに幅 1
    expect_size(jp_eaw_width::text_width("\x80\x80", false), 2, "lone continuation bytes");
    // 「あ」（E3 81 82）の途中で切れたものは、残りのバイトを 1 ずつ数える
    expect_size(jp_eaw_width::text_width("\xE3\x81", false), 2, "truncated 3-byte sequence");
    // 過剰な長さの符号化（C0 80 は U+0000 の不正な形）は 2 バイトとも幅 1
    expect_size(jp_eaw_width::text_width("\xC0\x80", false), 2, "overlong C0 80");
    // サロゲート（ED A0 80 = U+D800）は不正なので、3 バイトとも幅 1
    expect_size(jp_eaw_width::text_width("\xED\xA0\x80", false), 3, "surrogate ED A0 80");
    // 0x10FFFF を超える符号化（F4 90 80 80）は 4 バイトとも幅 1
    expect_size(jp_eaw_width::text_width("\xF4\x90\x80\x80", false), 4, "above 0x10FFFF");
    // 不正なバイトの後にも正しい文字は数えられる（「あ」は 2）
    expect_size(jp_eaw_width::text_width("\x80" "\xE3\x81\x82", false), 3, "invalid then wide");
}

/*
{
  "責務": { "run_all": "全ての検査を順に実行し、結果を標準出力に表示する" },
  "処理": [
    "各検査の関数を順に呼ぶ",
    "検査数と失敗数を標準出力に表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "失敗が 0 件なら 0、1 件以上なら 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する" },
  "エラー": {},
  "補足": []
}
*/
int run_all() {
    test_ascii_is_width_one();
    test_wide_chars();
    test_combining_is_zero();
    test_ambiguous_switch();
    test_text_width_sum();
    test_out_of_range_is_one();
    test_invalid_utf8_is_one_per_byte();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}

}  // namespace

int main() {
    return run_all();
}
