#include "jp_manuscript.hpp"

#include <cstdio>
#include <limits>
#include <stdexcept>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_size": "std::size_t の値が期待どおりかを検査する" },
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
  }
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: %zu, expected: %zu)\n", label, actual, expected);
    }
}

/*
{
  "責務": { "expect_invalid_argument": "関数を呼んだ時に std::invalid_argument が投げられることを検査する" },
  "処理": [
    "検査数を1増やす",
    "関数を呼び、std::invalid_argument が投げられたかを記録する",
    "投げられなければ失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "call": "検査する処理（引数なしで呼べる関数オブジェクト）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": { "その他の例外": "std::invalid_argument 以外の例外は捕まえず、そのまま伝える" }
}
*/
template <typename Call>
void expect_invalid_argument(Call call, const char* label) {
    ++g_checks;
    bool threw = false;
    try {
        call();
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    if (!threw) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (no std::invalid_argument)\n", label);
    }
}

/*
{
  "責務": { "run_tests": "枚数・行数・残りの字数・例外の検査をまとめて実行する" },
  "処理": [
    "0 字・1 字・400 字・401 字の枚数を検査する",
    "残りの字数（400 字は 400、401 字は 1、0 字は 0）を検査する",
    "行数（21 字は 2 行）の切り上げを検査する",
    "per_sheet と per_line が 0 のときの例外を検査する",
    "大きい値でのオーバーフローが無いことを検査する"
  ],
  "引数": {},
  "戻り値": { "int": "失敗が無ければ 0、あれば 1" },
  "副作用": { "標準出力": "成功時に検査数を表示する", "標準エラー": "失敗時に検査名を表示する" },
  "補足": ["原稿用紙は既定の 400 字詰め、行は既定の 20 字とする"]
}
*/
int run_tests() {
    namespace jm = jp_manuscript;
    const std::size_t max = std::numeric_limits<std::size_t>::max();

    // 枚数（既定は 400 字詰め）
    expect_size(jm::sheets_for(0), 0, "sheets_for: 0 字は 0 枚");
    expect_size(jm::sheets_for(1), 1, "sheets_for: 1 字は 1 枚");
    expect_size(jm::sheets_for(399), 1, "sheets_for: 399 字は 1 枚");
    expect_size(jm::sheets_for(400), 1, "sheets_for: 400 字は 1 枚");
    expect_size(jm::sheets_for(401), 2, "sheets_for: 401 字は 2 枚");
    expect_size(jm::sheets_for(800), 2, "sheets_for: 800 字は 2 枚");
    expect_size(jm::sheets_for(801), 3, "sheets_for: 801 字は 3 枚");

    // 枚数（字数を指定した場合）
    expect_size(jm::sheets_for(20, 10), 2, "sheets_for: 字数 10 の 20 字は 2 枚");
    expect_size(jm::sheets_for(21, 10), 3, "sheets_for: 字数 10 の 21 字は 3 枚");

    // 残りの字数（最後の 1 枚に書いた字数）
    expect_size(jm::remainder_for(0), 0, "remainder_for: 0 字は 0");
    expect_size(jm::remainder_for(1), 1, "remainder_for: 1 字は 1");
    expect_size(jm::remainder_for(399), 399, "remainder_for: 399 字は 399");
    expect_size(jm::remainder_for(400), 400, "remainder_for: 400 字は 400");
    expect_size(jm::remainder_for(401), 1, "remainder_for: 401 字は 1");
    expect_size(jm::remainder_for(800), 400, "remainder_for: 800 字は 400");
    expect_size(jm::remainder_for(20, 10), 10, "remainder_for: 字数 10 の 20 字は 10");
    expect_size(jm::remainder_for(21, 10), 1, "remainder_for: 字数 10 の 21 字は 1");

    // 行数（既定は 1 行 20 字）
    expect_size(jm::lines_for(0), 0, "lines_for: 0 字は 0 行");
    expect_size(jm::lines_for(1), 1, "lines_for: 1 字は 1 行");
    expect_size(jm::lines_for(20), 1, "lines_for: 20 字は 1 行");
    expect_size(jm::lines_for(21), 2, "lines_for: 21 字は 2 行");
    expect_size(jm::lines_for(400), 20, "lines_for: 400 字は 20 行");
    expect_size(jm::lines_for(401), 21, "lines_for: 401 字は 21 行");

    // 例外（0 で割る指定は std::invalid_argument）
    expect_invalid_argument([] { jp_manuscript::sheets_for(1, 0); },
                            "例外: sheets_for の per_sheet が 0");
    expect_invalid_argument([] { jp_manuscript::sheets_for(0, 0); },
                            "例外: sheets_for は字数 0 でも per_sheet が 0 なら例外");
    expect_invalid_argument([] { jp_manuscript::remainder_for(1, 0); },
                            "例外: remainder_for の per_sheet が 0");
    expect_invalid_argument([] { jp_manuscript::remainder_for(0, 0); },
                            "例外: remainder_for は字数 0 でも per_sheet が 0 なら例外");
    expect_invalid_argument([] { jp_manuscript::lines_for(1, 0); },
                            "例外: lines_for の per_line が 0");
    expect_invalid_argument([] { jp_manuscript::lines_for(0, 0); },
                            "例外: lines_for は字数 0 でも per_line が 0 なら例外");

    // オーバーフローしない（(chars + per - 1) を使うと溢れる値）
    expect_size(jm::sheets_for(max, 1), max, "オーバーフロー: sheets_for(max, 1) は max");
    expect_size(jm::sheets_for(max, max), 1, "オーバーフロー: sheets_for(max, max) は 1");
    expect_size(jm::sheets_for(max - 1, max), 1, "オーバーフロー: sheets_for(max - 1, max) は 1");
    expect_size(jm::lines_for(max, max), 1, "オーバーフロー: lines_for(max, max) は 1");
    expect_size(jm::remainder_for(max, max), max, "オーバーフロー: remainder_for(max, max) は max");

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_manuscript_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_manuscript_test: %d 件すべて OK\n", g_checks);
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
