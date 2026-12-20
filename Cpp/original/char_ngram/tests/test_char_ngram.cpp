#include "char_ngram.hpp"

#include <cstdio>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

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
  "責務": { "expect_ngrams": "ngrams の結果が期待するリストと一致するかを検査する" },
  "処理": [
    "検査数を1増やす",
    "ngrams の結果と期待するリストを比べ、違えば失敗数を増やして検査名を表示する"
  ],
  "引数": {
    "actual": "実際の ngrams の結果",
    "expected": "期待するリスト（先頭から順）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と件数を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_ngrams(const std::vector<std::u32string>& actual,
                   const std::vector<std::u32string>& expected,
                   const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual count: %zu, expected count: %zu)\n",
                     label, actual.size(), expected.size());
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
    bool thrown = false;
    try {
        call();
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    if (!thrown) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (std::invalid_argument was not thrown)\n", label);
    }
}

/*
{
  "責務": { "run_tests": "ngrams と count の検査をまとめて実行し、結果を終了コードで返す" },
  "処理": [
    "ngrams の基本の並びと境界（短い文字列・n が長い・空文字列）を検査する",
    "n が 0 の例外を検査する",
    "count と ngrams の件数が一致することを検査する",
    "絵文字が 1 文字として数えられることを検査する",
    "失敗が無ければ成功を、あれば失敗を返す"
  ],
  "引数": {},
  "戻り値": { "終了コード": "すべて成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力・標準エラー": "検査結果を表示する" },
  "エラー": {},
  "補足": ["テストは char_ngram の公開関数だけを使う"]
}
*/
int run_tests() {
    namespace cn = char_ngram;
    // 大きい値（オーバーフローの検査用）
    const std::size_t max = std::numeric_limits<std::size_t>::max();

    // 1 文字ずつの n-gram
    expect_ngrams(cn::ngrams(U"日本語", 1), {U"日", U"本", U"語"}, "ngrams: 日本語 の 1-gram");
    // 2 文字ずつの n-gram
    expect_ngrams(cn::ngrams(U"日本語", 2), {U"日本", U"本語"}, "ngrams: 日本語 の 2-gram");
    // 文字列と同じ長さの n-gram は 1 件
    expect_ngrams(cn::ngrams(U"日本語", 3), {U"日本語"}, "ngrams: 日本語 の 3-gram");
    // 文字列より n が長い場合は空
    expect_ngrams(cn::ngrams(U"日本語", 4), {}, "ngrams: n が長い場合は空");
    // 空文字列は、n が 1 以上なら空
    expect_ngrams(cn::ngrams(U"", 1), {}, "ngrams: 長さ 0 の文字列は空");
    expect_ngrams(cn::ngrams(U"", 3), {}, "ngrams: 長さ 0 で n が長い場合は空");

    // n が 0 は std::invalid_argument
    expect_invalid_argument([] { char_ngram::ngrams(U"日本語", 0); },
                            "例外: ngrams の n が 0");
    expect_invalid_argument([] { char_ngram::count(3, 0); },
                            "例外: count の n が 0");

    // count と ngrams の件数が一致する
    expect_size(cn::count(3, 1), cn::ngrams(U"日本語", 1).size(), "件数: 日本語 の 1-gram");
    expect_size(cn::count(3, 2), cn::ngrams(U"日本語", 2).size(), "件数: 日本語 の 2-gram");
    expect_size(cn::count(3, 4), cn::ngrams(U"日本語", 4).size(), "件数: 日本語 の 4-gram（長い n）");
    expect_size(cn::count(0, 1), cn::ngrams(U"", 1).size(), "件数: 長さ 0 の 1-gram");

    // 長さ 0 と n が長い場合は 0
    expect_size(cn::count(0, 1), 0, "count: 長さ 0 は 0 件");
    expect_size(cn::count(2, 5), 0, "count: n が長い場合は 0 件");

    // 境界の件数（length == n は 1 件）
    expect_size(cn::count(3, 3), 1, "count: length と n が同じなら 1 件");
    expect_size(cn::count(5, 2), 4, "count: 5 字の 2-gram は 4 件");

    // 減算で判定するので、大きい値でも溢れない
    expect_size(cn::count(max, 1), max, "オーバーフロー: count(max, 1) は max");
    expect_size(cn::count(max, max), 1, "オーバーフロー: count(max, max) は 1");
    expect_size(cn::count(max - 1, max), 0, "オーバーフロー: count(max - 1, max) は 0");

    // 絵文字（U+1F600）はコードポイントが 1 つなので 1 文字
    const std::u32string emoji = U"\U0001F600";
    expect_size(emoji.size(), 1, "絵文字: U+1F600 は 1 文字");
    expect_ngrams(cn::ngrams(emoji, 1), {emoji}, "絵文字: 1-gram は絵文字 1 件");
    expect_ngrams(cn::ngrams(U"a\U0001F600b", 2), {U"a\U0001F600", U"\U0001F600b"},
                  "絵文字: 絵文字を含む 2-gram");

    // 結合文字（濁点の結合形）は別の 1 文字として数える
    expect_size(cn::count(std::u32string(U"か\u3099").size(), 1), 2,
                "結合文字: か + 結合濁点 は 2 文字");

    if (g_failures != 0) {
        std::fprintf(stderr, "char_ngram_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("char_ngram_test: %d 件すべて OK\n", g_checks);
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
