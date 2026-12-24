#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_sparse_table.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査する式の文字列",
    "line": "検査を書いた行番号"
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
void check_true(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（行 %d）\n", expr, line);
    }
}

// 条件を検査し、失敗時は式と行番号を表示する
#define CHECK(cond) check_true((cond), #cond, __LINE__)

/*
{
  "責務": { "expect_throws": "関数が指定した例外を投げることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "関数を呼び、Ex が投げられれば成功とする",
    "例外が投げられない、または別の例外なら失敗数を増やす"
  ],
  "引数": {
    "f": "例外を投げることを期待する処理",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["例外の型は Ex で指定する"]
}
*/
template <typename Ex, typename F>
void expect_throws(F f, const char* label) {
    ++g_checks;
    try {
        f();
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（例外が投げられなかった）\n", label);
    } catch (const Ex&) {
        // 期待どおりの例外なので、何もしない
    } catch (...) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（別の例外が投げられた）\n", label);
    }
}

/*
{
  "責務": { "brute_min": "位置 l から r までの最小値を、全部の要素を走査して求める" },
  "処理": [
    "l から r までの範囲を std::min_element で走査する",
    "最小の要素の値を返す"
  ],
  "引数": {
    "values": "元の列",
    "l": "区間の左端（含む）",
    "r": "区間の右端（含む）"
  },
  "戻り値": { "min": "区間の最小値（比較による正解）" },
  "副作用": {},
  "エラー": {},
  "補足": ["sparse_table の正解として使う。遅いが、定義どおりの結果になる"]
}
*/
template <typename T>
T brute_min(const std::vector<T>& values, std::size_t l, std::size_t r) {
    return *std::min_element(values.begin() + static_cast<std::ptrdiff_t>(l),
                             values.begin() + static_cast<std::ptrdiff_t>(r + 1));
}

/*
{
  "責務": { "test_fixed_examples": "手で求めた答えと、固定の列での区間最小を比べる" },
  "処理": [
    "列 {5, 2, 8, 1, 9, 3} で、いくつかの区間の最小を問い合わせる",
    "期待する値と一致するかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["1 要素の区間と、列全体の区間も含める"]
}
*/
void test_fixed_examples() {
    const std::vector<int> values = {5, 2, 8, 1, 9, 3};
    jp_sparse_table::sparse_table<int> table(values);
    CHECK(table.size() == 6);
    CHECK(table.range_min(0, 0) == 5);
    CHECK(table.range_min(2, 2) == 8);
    CHECK(table.range_min(0, 1) == 2);
    CHECK(table.range_min(2, 4) == 1);
    CHECK(table.range_min(4, 5) == 3);
    CHECK(table.range_min(0, 5) == 1);
    CHECK(table.range_min(4, 4) == 9);
}

/*
{
  "責務": { "test_single_element": "要素が 1 つの列で、区間最小が元の値になることを検査する" },
  "処理": [
    "要素 {7} の列を構築し、区間 [0, 0] の最小が 7 になることを確かめる",
    "大きさが 1 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["段の数が 1 つだけの境界条件"]
}
*/
void test_single_element() {
    const std::vector<int> values = {7};
    jp_sparse_table::sparse_table<int> table(values);
    CHECK(table.size() == 1);
    CHECK(table.range_min(0, 0) == 7);
}

/*
{
  "責務": { "test_all_pairs_int": "整数の列で、全部の (l, r) の組を総当たりの最小と比べる" },
  "処理": [
    "大きさ 1 から 40 までの列を、固定の乱数で作る",
    "全部の l <= r の組で区間最小を問い合わせ、総当たりの最小と比べる",
    "列の大きさごとに、食い違いがなければ 1 つの検査として数える"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["負の値を含む列で確かめる"]
}
*/
void test_all_pairs_int() {
    std::mt19937 rng(12345);
    std::uniform_int_distribution<int> dist(-50, 50);
    for (std::size_t n = 1; n <= 40; ++n) {
        std::vector<int> values(n);
        for (int& v : values) {
            v = dist(rng);
        }
        jp_sparse_table::sparse_table<int> table(values);
        std::size_t mismatches = 0;
        for (std::size_t l = 0; l < n; ++l) {
            for (std::size_t r = l; r < n; ++r) {
                if (table.range_min(l, r) != brute_min(values, l, r)) {
                    ++mismatches;
                }
            }
        }
        CHECK(mismatches == 0);
    }
}

/*
{
  "責務": { "test_random_queries": "大きめの列で、ランダムな問い合わせを総当たりの最小と比べる" },
  "処理": [
    "大きさ 3000 の列を、固定の乱数で作る",
    "ランダムな区間 20000 個で区間最小を問い合わせ、総当たりの最小と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["2 の冪の境界をまたぐ長さの区間も、ランダムに含まれる"]
}
*/
void test_random_queries() {
    std::mt19937 rng(20260101);
    std::uniform_int_distribution<int> value_dist(0, 1000000);
    const std::size_t n = 3000;
    std::vector<int> values(n);
    for (int& v : values) {
        v = value_dist(rng);
    }
    jp_sparse_table::sparse_table<int> table(values);
    std::uniform_int_distribution<std::size_t> pos_dist(0, n - 1);
    std::size_t mismatches = 0;
    for (int q = 0; q < 20000; ++q) {
        std::size_t a = pos_dist(rng);
        std::size_t b = pos_dist(rng);
        const std::size_t l = std::min(a, b);
        const std::size_t r = std::max(a, b);
        if (table.range_min(l, r) != brute_min(values, l, r)) {
            ++mismatches;
        }
    }
    CHECK(mismatches == 0);
}

/*
{
  "責務": { "test_string_values": "文字列の列でも、比較とコピーが働いて区間最小が正しいことを検査する" },
  "処理": [
    "日本語を含む文字列の列を作る",
    "全部の (l, r) の組で区間最小を問い合わせ、総当たりの最小と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["T が int 以外でも使えることを確かめる"]
}
*/
void test_string_values() {
    const std::vector<std::string> values = {"東京", "あ", "大阪", "京都", "い", "札幌", "a", "Z"};
    jp_sparse_table::sparse_table<std::string> table(values);
    std::size_t mismatches = 0;
    for (std::size_t l = 0; l < values.size(); ++l) {
        for (std::size_t r = l; r < values.size(); ++r) {
            if (table.range_min(l, r) != brute_min(values, l, r)) {
                ++mismatches;
            }
        }
    }
    CHECK(mismatches == 0);
    CHECK(table.range_min(0, 3) == "あ");
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名（構築・区間最小）が、英語の名前と同じ結果になることを検査する" },
  "処理": [
    "構築 で表を作り、大きさを確かめる",
    "区間最小 で問い合わせ、range_min と同じ値になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["構築 は sparse_table<T> を返すため、型を明示せずに使える"]
}
*/
void test_japanese_aliases() {
    const std::vector<int> values = {4, 9, 1, 7};
    auto table = jp_sparse_table::構築(values);
    CHECK(table.size() == 4);
    CHECK(table.区間最小(0, 3) == 1);
    CHECK(table.区間最小(0, 1) == table.range_min(0, 1));
    CHECK(table.区間最小(1, 3) == 1);
    CHECK(table.区間最小(3, 3) == 7);
}

/*
{
  "責務": { "test_errors": "空の列、範囲外、l > r で、規則どおりの例外が投げられることを検査する" },
  "処理": [
    "空の列の構築で std::invalid_argument が投げられることを確かめる",
    "r が列の大きさ以上の問い合わせで std::out_of_range が投げられることを確かめる",
    "l が r より大きい問い合わせで std::out_of_range が投げられることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外が投げられない場合は失敗として数える"]
}
*/
void test_errors() {
    const std::vector<int> empty;
    expect_throws<std::invalid_argument>(
        [&empty]() { jp_sparse_table::sparse_table<int> t(empty); },
        "空の列の構築");

    const std::vector<int> values = {1, 2, 3};
    jp_sparse_table::sparse_table<int> table(values);
    expect_throws<std::out_of_range>([&table]() { (void)table.range_min(0, 3); }, "r が大きさ以上");
    expect_throws<std::out_of_range>([&table]() { (void)table.range_min(3, 3); }, "l が大きさ以上");
    expect_throws<std::out_of_range>([&table]() { (void)table.range_min(2, 1); }, "l が r より大きい");
    expect_throws<std::out_of_range>([&table]() { (void)table.区間最小(1, 0); }, "区間最小で l が r より大きい");
}

/*
{
  "責務": { "test_ctad_and_copy": "型の推論（CTAD）と、表のコピーで答えが変わらないことを検査する" },
  "処理": [
    "sparse_table を型引数なしで構築し、大きさを確かめる",
    "コピーした表で、同じ区間の最小が元の表と一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_ctad_and_copy() {
    const std::vector<double> values = {2.5, -1.0, 3.25};
    jp_sparse_table::sparse_table table(values);
    jp_sparse_table::sparse_table<double> copy = table;
    CHECK(table.size() == 3);
    CHECK(copy.range_min(0, 2) == -1.0);
    CHECK(copy.range_min(0, 0) == 2.5);
}

}  // namespace

/*
{
  "責務": { "main": "sparse_table ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "固定の例、総当たりとの比較、文字列、日本語の別名、エラー、型推論の検査を順に実行する",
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
    test_fixed_examples();
    test_single_element();
    test_all_pairs_int();
    test_random_queries();
    test_string_values();
    test_japanese_aliases();
    test_errors();
    test_ctad_and_copy();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
