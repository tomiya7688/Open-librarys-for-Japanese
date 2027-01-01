#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_count_min.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_impl": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、式と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "line": "検査を書いた行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_impl(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL (line %d): %s\n", line, expr);
    }
}

// 条件を検査する。失敗時は式と行番号を表示する
#define CHECK(cond) check_impl((cond), #cond, __LINE__)

/*
{
  "責務": { "make_item": "語彙の中から乱数で選んだ要素名を作る" },
  "処理": [
    "0 から vocab - 1 の番号を乱数で選ぶ",
    "番号を付けた文字列を返す"
  ],
  "引数": {
    "rng": "乱数生成器（呼び出し側が種を決める）",
    "vocab": "語彙の大きさ（1 以上）"
  },
  "戻り値": {
    "item": "選んだ要素名"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["日本語の要素名も混ぜ、UTF-8 のバイト列としても扱えることを確かめる"]
}
*/
std::string make_item(std::mt19937& rng, std::size_t vocab) {
    std::uniform_int_distribution<std::size_t> pick(0, vocab - 1);
    const std::size_t n = pick(rng);
    if (n % 5 == 0) {
        // 日本語の要素名（UTF-8）
        return "語" + std::to_string(n);
    }
    return "w" + std::to_string(n);
}

// 真の回数以上になることを、乱数の入力で検査する（幅を狭くして衝突を多く起こす）
void test_overestimate_random() {
    for (unsigned seed = 1; seed <= 5; ++seed) {
        std::mt19937 rng(seed);
        jp_count_min::CountMin sketch = jp_count_min::count_min_new(64, 4);
        // 真の回数の表
        std::map<std::string, std::uint64_t> truth;
        std::uniform_int_distribution<std::uint64_t> amount(1, 3);
        for (int i = 0; i < 2000; ++i) {
            const std::string item = make_item(rng, 300);
            const std::uint64_t count = amount(rng);
            jp_count_min::count_min_add(sketch, item, count);
            truth[item] += count;
        }
        // 全ての語彙（加算していない語も含む）について、推定が真値以上か確かめる
        for (std::size_t n = 0; n < 300; ++n) {
            const std::string item = (n % 5 == 0) ? "語" + std::to_string(n) : "w" + std::to_string(n);
            const auto found = truth.find(item);
            const std::uint64_t real = (found == truth.end()) ? 0 : found->second;
            CHECK(jp_count_min::count_min_estimate(sketch, item) >= real);
        }
    }
}

// 幅が十分に広く、要素が少ない時は正確な回数を返す（種は固定なので結果も固定）
void test_exact_in_wide_sketch() {
    jp_count_min::CountMin sketch = jp_count_min::count_min_new(1 << 16, 5);
    jp_count_min::count_min_add(sketch, "apple", 3);
    jp_count_min::count_min_add(sketch, "りんご", 2);
    jp_count_min::count_min_add(sketch, "apple");
    CHECK(jp_count_min::count_min_estimate(sketch, "apple") == 4);
    CHECK(jp_count_min::count_min_estimate(sketch, "りんご") == 2);
    CHECK(jp_count_min::count_min_estimate(sketch, "banana") == 0);
}

// 回数 0 の加算は何も変えず、既定の回数は 1 である
void test_add_zero_and_default() {
    jp_count_min::CountMin sketch = jp_count_min::count_min_new(1 << 12, 3);
    jp_count_min::count_min_add(sketch, "x", 0);
    CHECK(jp_count_min::count_min_estimate(sketch, "x") == 0);
    jp_count_min::count_min_add(sketch, "x");
    CHECK(jp_count_min::count_min_estimate(sketch, "x") == 1);
}

// 幅や深さが 0 の時、または積が大きすぎる時は std::invalid_argument になる
void test_invalid_shape() {
    bool threw = false;
    try {
        jp_count_min::count_min_new(0, 3);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);

    threw = false;
    try {
        jp_count_min::count_min_new(3, 0);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);

    threw = false;
    try {
        jp_count_min::count_min_new(std::numeric_limits<std::size_t>::max(), 2);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
}

// 計数表の大きさが合わない構造体は、加算と推定で std::invalid_argument になる
void test_inconsistent_struct() {
    jp_count_min::CountMin broken{8, 2, std::vector<std::uint64_t>(3, 0)};
    bool threw = false;
    try {
        jp_count_min::count_min_estimate(broken, "x");
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);

    threw = false;
    try {
        jp_count_min::count_min_add(broken, "x");
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
}

// 計数が上限を超える加算は std::overflow_error になり、以前の値は変わらない
void test_overflow_is_atomic() {
    jp_count_min::CountMin sketch = jp_count_min::count_min_new(1 << 10, 2);
    const std::uint64_t max = std::numeric_limits<std::uint64_t>::max();
    jp_count_min::count_min_add(sketch, "big", max - 1);
    CHECK(jp_count_min::count_min_estimate(sketch, "big") == max - 1);

    bool threw = false;
    try {
        jp_count_min::count_min_add(sketch, "big", 2);
    } catch (const std::overflow_error&) {
        threw = true;
    }
    CHECK(threw);
    CHECK(jp_count_min::count_min_estimate(sketch, "big") == max - 1);
}

// 日本語の別名が、英語名と同じ結果を返す
void test_japanese_alias() {
    jp_count_min::CountMin a = jp_count_min::count_min_new(256, 4);
    jp_count_min::CountMin b = jp_count_min::カウントミン_作成(256, 4);
    CHECK(a.width == b.width && a.depth == b.depth && a.counters == b.counters);

    jp_count_min::count_min_add(a, "語", 5);
    jp_count_min::カウントミン_加算(b, "語", 5);
    CHECK(a.counters == b.counters);
    CHECK(jp_count_min::count_min_estimate(a, "語") == jp_count_min::カウントミン_推定(b, "語"));
    CHECK(jp_count_min::カウントミン_推定(b, "語") == 5);
}

}  // namespace

int main() {
    test_overestimate_random();
    test_exact_in_wide_sketch();
    test_add_zero_and_default();
    test_invalid_shape();
    test_inconsistent_struct();
    test_overflow_is_atomic();
    test_japanese_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
