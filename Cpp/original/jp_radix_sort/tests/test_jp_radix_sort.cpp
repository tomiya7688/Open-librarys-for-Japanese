#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <string>
#include <vector>

#include "jp_radix_sort.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_result": "検査の結果を数え、失敗なら検査名を標準エラーへ表示する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を 1 増やし、検査名を表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_result(bool ok, const std::string& label) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label.c_str());
    }
}

// 条件を検査し、失敗したら式の文字列と場所を検査名にする
#define CHECK(cond) check_result((cond), std::string(__FILE__) + ":" + std::to_string(__LINE__) + " " #cond)

/*
{
  "責務": { "reference_sort": "検査の正解として、std::sort で昇順に並べた列を返す" },
  "処理": [
    "入力を複製する",
    "std::sort で昇順に並べる"
  ],
  "引数": {
    "values": "並べ替える値の列"
  },
  "戻り値": { "sorted": "std::sort で昇順に並べた新しい列" },
  "副作用": {},
  "エラー": {},
  "補足": ["radix_sort の結果と比べるための正解"]
}
*/
std::vector<std::uint32_t> reference_sort(const std::vector<std::uint32_t>& values) {
    std::vector<std::uint32_t> sorted(values);
    std::sort(sorted.begin(), sorted.end());
    return sorted;
}

/*
{
  "責務": { "compare_with_reference": "radix_sort の結果を std::sort の結果と比べ、検査数を記録する" },
  "処理": [
    "入力を radix_sort と reference_sort へ渡す",
    "両方の結果が一致するかを検査する",
    "入力が変更されていないことを検査する"
  ],
  "引数": {
    "values": "検査する値の列",
    "label": "失敗時に表示する検査の名前の基になる文字列"
  },
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void compare_with_reference(const std::vector<std::uint32_t>& values, const std::string& label) {
    const std::vector<std::uint32_t> original(values);
    const std::vector<std::uint32_t> expected = reference_sort(values);
    const std::vector<std::uint32_t> actual = jp_radix_sort::radix_sort(values);
    check_result(actual == expected, label + " (radix_sort matches std::sort)");
    check_result(actual.size() == values.size(), label + " (size is kept)");
    check_result(values == original, label + " (input is not modified)");
}

/*
{
  "責務": { "test_fixed_patterns": "空・1 要素・全部同じ・逆順などの固定の入力を検査する" },
  "処理": [
    "空の列、1 要素の列を検査する",
    "全部同じ値の列、逆順の列を検査する",
    "最大値 0xFFFFFFFF と 0 を含む列、桁ごとに値が分かれる列を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_fixed_patterns() {
    compare_with_reference({}, "empty");
    compare_with_reference({0U}, "one zero");
    compare_with_reference({0xFFFFFFFFU}, "one max");
    compare_with_reference(std::vector<std::uint32_t>(100, 7U), "all same");
    compare_with_reference(std::vector<std::uint32_t>(100, 0xFFFFFFFFU), "all max");

    std::vector<std::uint32_t> reversed;
    for (std::uint32_t v = 1000; v > 0; --v) {
        reversed.push_back(v - 1);
    }
    compare_with_reference(reversed, "reversed 0..999");

    compare_with_reference({0xFFFFFFFFU, 0U, 1U, 0xFFU, 0x100U, 0x10000U, 0x1000000U, 0xFFFFFFFEU}, "max and zero mix");
    compare_with_reference({0x00FF00FFU, 0xFF00FF00U, 0x0F0F0F0FU, 0xF0F0F0F0U}, "byte patterns");
}

/*
{
  "責務": { "test_random_patterns": "固定の seed の乱数の列を、std::sort の結果と照合する" },
  "処理": [
    "固定の seed の std::mt19937 で、いくつかの長さの列を作る",
    "全範囲の値の列と、値の範囲を狭めた列（同じ値が多い列）をそれぞれ検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["seed を固定するので、何度実行しても同じ列で検査する"]
}
*/
void test_random_patterns() {
    std::mt19937 engine(20261224U);
    const std::size_t sizes[] = {1, 2, 3, 17, 255, 256, 257, 1000, 50000};
    for (const std::size_t n : sizes) {
        std::vector<std::uint32_t> full;
        std::vector<std::uint32_t> narrow;
        for (std::size_t i = 0; i < n; ++i) {
            full.push_back(engine());
            narrow.push_back(engine() % 16U);
        }
        compare_with_reference(full, "random full n=" + std::to_string(n));
        compare_with_reference(narrow, "random narrow n=" + std::to_string(n));
    }
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名 基数ソート が radix_sort と同じ結果を返すことを検査する" },
  "処理": [
    "乱数の列と固定の列を、基数ソートと radix_sort の両方へ渡す",
    "両方の結果が一致することを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::vector<std::uint32_t> fixed = {5U, 3U, 0xFFFFFFFFU, 0U, 3U, 256U};
    CHECK(jp_radix_sort::基数ソート(fixed) == jp_radix_sort::radix_sort(fixed));
    CHECK(jp_radix_sort::基数ソート(fixed) == reference_sort(fixed));

    std::mt19937 engine(7U);
    std::vector<std::uint32_t> random;
    for (int i = 0; i < 4096; ++i) {
        random.push_back(engine());
    }
    CHECK(jp_radix_sort::基数ソート(random) == jp_radix_sort::radix_sort(random));
    CHECK(jp_radix_sort::基数ソート(random) == reference_sort(random));
    CHECK(jp_radix_sort::基数ソート({}).empty());
}

}  // namespace

/*
{
  "責務": { "main": "radix_sort ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "固定の入力、乱数の入力、日本語の別名の検査を順に実行する",
    "検査数と失敗数を表示し、失敗があれば 1 を返す"
  ],
  "引数": {},
  "戻り値": { "status": "全部成功なら 0、失敗が 1 つでもあれば 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する", "標準エラー": "失敗した検査名を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
    test_fixed_patterns();
    test_random_patterns();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
