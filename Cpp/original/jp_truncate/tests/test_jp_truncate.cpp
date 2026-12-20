#include "jp_truncate.hpp"

#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_string": "文字列が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
  ],
  "引数": {
    "actual": "実際の文字列",
    "expected": "期待する文字列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_string(const std::string& actual, const std::string& expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: \"%s\", expected: \"%s\")\n",
                     label, actual.c_str(), expected.c_str());
    }
}

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "条件が偽なら失敗数を増やし、検査名を標準エラーに表示する"
  ],
  "引数": {
    "condition": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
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
  "責務": { "run_tests": "表示幅による切り詰めの検査をまとめて実行する" },
  "処理": [
    "半角だけの文字列を切る検査を行う",
    "全角だけの文字列を 2 単位で切る検査を行う",
    "切った後の表示幅が max_width 以下になることを検査する",
    "省略記号の幅が大きい場合の検査を行う",
    "空文字と、収まる文字列はそのまま返ることを検査する",
    "全角の境目、U+303F、不正な UTF-8 の検査を行う"
  ],
  "引数": {},
  "戻り値": { "int": "失敗が無ければ 0、あれば 1" },
  "副作用": { "標準出力": "成功時に検査数を表示する", "標準エラー": "失敗時に検査名を表示する" },
  "補足": [
    "期待値は手計算で確かめた値だけを使う",
    "省略記号 … は U+2026（E2 80 A6、幅 1）"
  ]
}
*/
int run_tests() {
    namespace jt = jp_truncate;
    const std::string ellipsis_dots = "...";
    const std::string ellipsis_char = "\xE2\x80\xA6";  // …（幅 1）
    const std::string wide_text = "あいうえお";        // 幅 10

    // 半角だけ（幅 1 ずつ）
    expect_string(jt::truncate_width("abcdef", 6, ellipsis_dots), "abcdef",
                  "半角: 幅 6 に収まる 6 字はそのまま");
    expect_string(jt::truncate_width("abcdef", 5, ellipsis_dots), "ab...",
                  "半角: 幅 5 なら 2 字と省略記号 3 幅");
    expect_string(jt::truncate_width("abcdef", 4, ellipsis_dots), "a...",
                  "半角: 幅 4 なら 1 字と省略記号 3 幅");
    expect_string(jt::truncate_width("abcdef", 3, ellipsis_dots), "...",
                  "半角: 幅 3 なら本文は 0 字で省略記号だけ");
    expect_string(jt::truncate_width("abcdef", 2, ellipsis_dots), "ab",
                  "半角: 省略記号 3 幅が 2 を超えるので省略記号なしで 2 字");
    expect_string(jt::truncate_width("abcdef", 2, ""), "ab",
                  "半角: 空の省略記号で幅 2 なら 2 字");

    // 全角だけ（幅 2 ずつ）
    expect_string(jt::truncate_width(wide_text, 10, ellipsis_dots), wide_text,
                  "全角: 幅 10 に収まる 5 字はそのまま");
    expect_string(jt::truncate_width(wide_text, 6, ellipsis_dots), "あ...",
                  "全角: 幅 6 なら 1 字（幅 2）と省略記号 3 幅");
    expect_string(jt::truncate_width(wide_text, 5, ellipsis_char), "あい\xE2\x80\xA6",
                  "全角: 幅 5 なら 2 字（幅 4）と省略記号 1 幅");
    expect_string(jt::truncate_width(wide_text, 4, ellipsis_dots), "...",
                  "全角: 幅 4 は 1 字（幅 2）が省略記号 3 幅と合わず、省略記号だけ");
    expect_string(jt::truncate_width(wide_text, 2, ""), "あ",
                  "全角: 幅 2 の空の省略記号では 1 字");
    expect_string(jt::truncate_width(wide_text, 3, ""), "あ",
                  "全角: 幅 3 でも 2 字目（幅 4）は入らず 1 字");

    // 文字の途中で切らない（半角と全角が混ざる場合）
    expect_string(jt::truncate_width("aあb", 2, ""), "a",
                  "境目: 幅 2 では全角 1 字（幅 2）を入れると 3 になるので 1 字");
    expect_string(jt::truncate_width("aあb", 3, ""), "aあ",
                  "境目: 幅 3 なら半角 1 字と全角 1 字で 3");

    // 省略記号の幅が大きい場合は、省略記号なしで切る
    expect_string(jt::truncate_width("abcdef", 3, "あいう"), "abc",
                  "省略記号が幅 6 で max 3 を超える: 省略記号なしで幅 3");
    expect_string(jt::truncate_width(wide_text, 7, "あいう"), "あいう",
                  "省略記号が幅 6 で max 7: 本文は 1 字も入らず、省略記号だけ");
    expect_string(jt::truncate_width("abcdefgh", 6, "あいう"), "あいう",
                  "省略記号の幅がちょうど max_width なら省略記号だけ");

    // 空文字と、収まる文字列はそのまま返る
    expect_string(jt::truncate_width("", 5, ellipsis_dots), "",
                  "空文字: 空文字は空文字");
    expect_string(jt::truncate_width("", 0, ""), "",
                  "空文字: 幅 0 でも空文字");
    expect_string(jt::truncate_width("abc", 3, ellipsis_dots), "abc",
                  "収まる: 幅がちょうど max_width の半角");
    expect_string(jt::truncate_width("あい", 4, ellipsis_dots), "あい",
                  "収まる: 幅がちょうど max_width の全角");

    // 切った後の表示幅が max_width 以下になる（全組み合わせ）
    const std::string_view samples[] = {"abcdef", "あいうえお", "aあbいc", "A全B角"};
    const std::string_view ellipses[] = {"", "...", "\xE2\x80\xA6", "あ"};
    bool width_ok = true;
    for (const std::string_view sample : samples) {
        for (const std::string_view mark : ellipses) {
            for (std::size_t max_width = 0; max_width <= 12; ++max_width) {
                const std::string result = jt::truncate_width(sample, max_width, mark);
                if (jt::detail::text_width(result) > max_width) {
                    width_ok = false;
                }
            }
        }
    }
    expect_true(width_ok, "表示幅: 切った後の幅は max_width 以下");

    // U+303F は幅 1、U+3000 は幅 2
    expect_string(jt::truncate_width("\xE3\x80\xBF" "a", 1, ""), "\xE3\x80\xBF",
                  "簡易表: U+303F は幅 1 なので 1 字入る");
    expect_string(jt::truncate_width("\xE3\x80\x80" "a", 1, ""), "",
                  "簡易表: U+3000 は幅 2 なので 1 では入らない");

    // 不正な UTF-8 でも範囲外を読まず、止まる（検査はしない）
    expect_string(jt::truncate_width("\xFF" "abc", 2, ""), "\xFF" "a",
                  "不正: 不正な先頭バイトは幅 1 として数える");
    expect_string(jt::truncate_width("\xE3\x81", 0, ""), "",
                  "不正: 途中で終わる UTF-8 でも幅 0 なら空文字");

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_truncate_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_truncate_test: %d 件すべて OK\n", g_checks);
    return 0;
}

}  // namespace

/*
{
  "責務": { "main": "テストを実行し、結果を終了コードで返す" },
  "処理": ["run_tests を呼ぶ"],
  "引数": {},
  "戻り値": { "int": "run_tests の結果（成功 0、失敗 1）" },
  "副作用": { "標準出力・標準エラー": "run_tests の表示を行う" }
}
*/
int main() {
    return run_tests();
}
