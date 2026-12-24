#include <cstddef>
#include <cstdio>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "jp_fenwick.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "record_check": "検査の結果を数え、失敗なら検査名を標準エラーに表示する" },
  "処理": [
    "検査数を 1 増やす",
    "ok が偽なら失敗数を 1 増やし、検査名と行番号を表示する"
  ],
  "引数": {
    "ok": "検査の結果",
    "label": "検査の名前（失敗時に表示する）",
    "line": "検査の行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void record_check(bool ok, const char* label, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（%d 行目）\n", label, line);
    }
}

// 条件が真であることを検査する。失敗時は式と行番号を表示する
#define CHECK(expr) record_check(static_cast<bool>(expr), #expr, __LINE__)

/*
{
  "責務": { "expect_throw": "関数の呼び出しが指定した例外を投げることを検査する" },
  "処理": [
    "fn を実行し、例外 E が投げられれば成功とする",
    "例外が投げられない、または別の型の例外なら失敗とする"
  ],
  "引数": {
    "fn": "検査する処理（例外を投げるかもしれない関数）",
    "label": "検査の名前（失敗時に表示する）",
    "line": "検査の行番号"
  },
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["テンプレート引数 E に期待する例外の型を指定する"]
}
*/
template <typename E, typename Fn>
void expect_throw(Fn fn, const char* label, int line) {
    bool thrown = false;
    try {
        fn();
    } catch (const E&) {
        thrown = true;
    } catch (...) {
        thrown = false;
    }
    record_check(thrown, label, line);
}

// 処理が指定した例外 E を投げることを検査する
#define CHECK_THROW(E, expr) expect_throw<E>([&]() { expr; }, #expr, __LINE__)

/*
{
  "責務": { "naive_prefix": "総当たりで、位置 0 から i までの和を求める" },
  "処理": [
    "先頭から i までの要素を順に足す"
  ],
  "引数": {
    "values": "元の数値列",
    "i": "位置（0 始まり、両端を含む）"
  },
  "戻り値": { "和": "位置 0 から i までの和" },
  "副作用": {},
  "エラー": {},
  "補足": ["Fenwick 木の結果と比べるための正解。テストの値は小さいので溢れない"]
}
*/
long long naive_prefix(const std::vector<long long>& values, std::size_t i) {
    long long sum = 0;
    for (std::size_t k = 0; k <= i; ++k) {
        sum += values[k];
    }
    return sum;
}

/*
{
  "責務": { "test_random_against_naive": "ランダムな加算と問い合わせの列で、Fenwick 木を総当たりの結果と比べる" },
  "処理": [
    "要素数 n を 1 から 40 まで変えて、各 n で乱数の操作列を実行する",
    "加算のたびに元の配列へも加える",
    "問い合わせのたびに、先頭の和と区間和を総当たりの結果と比べる"
  ],
  "引数": {
    "seed": "乱数の種"
  },
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["種を固定するので、毎回同じ操作列で検査する"]
}
*/
void test_random_against_naive(unsigned int seed) {
    std::mt19937 rng(seed);
    for (std::size_t n = 1; n <= 40; ++n) {
        jp_fenwick::fenwick_tree tree = jp_fenwick::構築(n);
        std::vector<long long> values(n, 0);
        std::uniform_int_distribution<std::size_t> pos(0, n - 1);
        std::uniform_int_distribution<long long> val(-1000, 1000);
        for (int step = 0; step < 200; ++step) {
            if (rng() % 2 == 0) {
                const std::size_t i = pos(rng);
                const long long d = val(rng);
                values[i] += d;
                jp_fenwick::加算(tree, i, d);
            } else {
                std::size_t a = pos(rng);
                std::size_t b = pos(rng);
                if (a > b) {
                    std::swap(a, b);
                }
                long long expected_range = 0;
                for (std::size_t k = a; k <= b; ++k) {
                    expected_range += values[k];
                }
                CHECK(jp_fenwick::先頭の和(tree, b) == naive_prefix(values, b));
                CHECK(jp_fenwick::区間和(tree, a, b) == expected_range);
            }
        }
        // 最後に全位置の先頭の和を確かめる
        for (std::size_t i = 0; i < n; ++i) {
            CHECK(tree.prefix_sum(i) == naive_prefix(values, i));
        }
    }
}

/*
{
  "責務": { "test_basic": "初期値と、単純な加算と和の結果を確かめる" },
  "処理": [
    "要素数 5 の木は、すべての先頭の和が 0 である",
    "位置を指定して加算し、先頭の和と区間和が期待値になることを確かめる",
    "負の値を加えた結果も確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_basic() {
    jp_fenwick::fenwick_tree tree(5);
    for (std::size_t i = 0; i < 5; ++i) {
        CHECK(tree.prefix_sum(i) == 0);
    }
    tree.add(0, 3);
    tree.add(2, 4);
    tree.add(4, -1);
    CHECK(tree.prefix_sum(0) == 3);
    CHECK(tree.prefix_sum(1) == 3);
    CHECK(tree.prefix_sum(2) == 7);
    CHECK(tree.prefix_sum(4) == 6);
    CHECK(tree.range_sum(1, 3) == 4);
    CHECK(tree.range_sum(0, 4) == 6);
    CHECK(tree.range_sum(3, 3) == 0);
    CHECK(tree.range_sum(4, 4) == -1);
}

/*
{
  "責務": { "test_aliases": "日本語の別名が、対応する関数と同じ結果を返すことを確かめる" },
  "処理": [
    "構築・加算・先頭の和・区間和を使い、英語名の関数と結果を比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_aliases() {
    jp_fenwick::fenwick_tree tree = jp_fenwick::構築(4);
    jp_fenwick::加算(tree, 1, 10);
    jp_fenwick::加算(tree, 3, 5);
    CHECK(jp_fenwick::先頭の和(tree, 1) == 10);
    CHECK(jp_fenwick::先頭の和(tree, 3) == 15);
    CHECK(jp_fenwick::区間和(tree, 2, 3) == 5);
    CHECK(jp_fenwick::区間和(tree, 0, 3) == tree.range_sum(0, 3));
}

/*
{
  "責務": { "test_range_errors": "範囲外の位置と、l > r の例外を確かめる" },
  "処理": [
    "要素数 0 の木では、加算と先頭の和が範囲外になる",
    "要素数 5 の木で、範囲外の位置と l > r を指定して例外を確かめる",
    "例外が出た後も、木の内容が変わっていないことを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["要素数 0 の木は空でも作れる"]
}
*/
void test_range_errors() {
    jp_fenwick::fenwick_tree empty(0);
    CHECK_THROW(std::out_of_range, empty.add(0, 1));
    CHECK_THROW(std::out_of_range, empty.prefix_sum(0));

    jp_fenwick::fenwick_tree tree(5);
    tree.add(1, 7);
    CHECK_THROW(std::out_of_range, tree.add(5, 1));
    CHECK_THROW(std::out_of_range, tree.prefix_sum(5));
    CHECK_THROW(std::out_of_range, tree.range_sum(0, 5));
    CHECK_THROW(std::out_of_range, tree.range_sum(5, 5));
    CHECK_THROW(std::invalid_argument, tree.range_sum(3, 2));
    // 例外の後も木の内容は変わらない
    CHECK(tree.prefix_sum(4) == 7);
    CHECK(tree.range_sum(1, 1) == 7);
}

/*
{
  "責務": { "test_overflow": "和のオーバーフローを例外で知らせ、木が壊れないことを確かめる" },
  "処理": [
    "最大値を加えた後、同じ区間を担当する添字への加算がオーバーフローすれば overflow_error を投げる",
    "その後も、以前の値が残っていることを確かめる",
    "途中の和が溢れる問い合わせで overflow_error を投げることを確かめる",
    "負の方向の溢れも確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_overflow() {
    const long long kMax = std::numeric_limits<long long>::max();
    const long long kMin = std::numeric_limits<long long>::min();

    jp_fenwick::fenwick_tree tree(2);
    tree.add(0, kMax);
    // 位置 1 を担当する添字は位置 0 も含むので、加算で溢れる
    CHECK_THROW(std::overflow_error, tree.add(1, 1));
    CHECK(tree.prefix_sum(0) == kMax);
    CHECK(tree.range_sum(0, 0) == kMax);

    jp_fenwick::fenwick_tree tree2(3);
    tree2.add(0, kMax);
    tree2.add(2, 1);
    // 位置 0..1 の和と位置 2 の和を足すと溢れる
    CHECK_THROW(std::overflow_error, tree2.prefix_sum(2));
    CHECK(tree2.prefix_sum(1) == kMax);

    jp_fenwick::fenwick_tree tree3(2);
    tree3.add(0, kMin);
    CHECK_THROW(std::overflow_error, tree3.add(1, -1));
    CHECK(tree3.prefix_sum(0) == kMin);
    CHECK(tree3.prefix_sum(1) == kMin);
    CHECK_THROW(std::overflow_error, tree2.range_sum(2, 2));
}

/*
{
  "責務": { "test_large_n": "大きめの要素数で、総当たりと比べて結果が一致することを確かめる" },
  "処理": [
    "要素数 1000 の木に、乱数の値を順に加える",
    "ところどころの位置で、先頭の和を総当たりの結果と比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["ASan・UBSan 付きでも時間が長くならないように、回数を絞っている"]
}
*/
void test_large_n() {
    const std::size_t n = 1000;
    std::mt19937 rng(12345);
    std::uniform_int_distribution<long long> val(-100000, 100000);
    jp_fenwick::fenwick_tree tree(n);
    std::vector<long long> values(n, 0);
    for (std::size_t i = 0; i < n; ++i) {
        values[i] = val(rng);
        tree.add(i, values[i]);
    }
    for (std::size_t i = 0; i < n; i += 37) {
        CHECK(tree.prefix_sum(i) == naive_prefix(values, i));
    }
    CHECK(tree.prefix_sum(n - 1) == naive_prefix(values, n - 1));
}

}  // namespace

int main() {
    test_basic();
    test_aliases();
    test_range_errors();
    test_overflow();
    test_large_n();
    test_random_against_naive(1U);
    test_random_against_naive(2026U);

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
