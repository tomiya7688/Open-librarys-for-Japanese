#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "jp_interval_tree.hpp"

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

// 半開区間の列の型
using intervals_t = std::vector<std::pair<std::int64_t, std::int64_t>>;

/*
{
  "責務": { "expect_invalid": "関数を呼んだときに std::invalid_argument が投げられることを検査する" },
  "処理": [
    "関数を呼び、std::invalid_argument が投げられたかを記録する",
    "投げられなければ、検査名を付けて失敗として数える"
  ],
  "引数": {
    "f": "検査対象の呼び出し（引数なしの関数オブジェクト）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外の種類が違う場合は投げられなかったとみなす"]
}
*/
template <class F>
void expect_invalid(F f, const std::string& label) {
    bool thrown = false;
    try {
        f();
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    check_result(thrown, label);
}

/*
{
  "責務": { "random_in": "固定 seed の乱数から、閉区間 [lo, hi] の一様な整数（近似）を返す" },
  "処理": [
    "乱数機から 64 ビットの値を取り、範囲の幅で割った余りに下限を足す"
  ],
  "引数": {
    "rng": "使用する乱数機（呼び出しごとに状態が進む）",
    "lo": "下限（含む）",
    "hi": "上限（含む）"
  },
  "戻り値": { "value": "[lo, hi] の範囲の整数" },
  "副作用": { "rng": "乱数機の状態を 1 つ進める" },
  "エラー": {},
  "補足": ["lo <= hi を前提にする"]
}
*/
std::int64_t random_in(std::mt19937_64& rng, std::int64_t lo, std::int64_t hi) {
    const std::uint64_t span = static_cast<std::uint64_t>(hi - lo) + 1U;
    return lo + static_cast<std::int64_t>(rng() % span);
}

/*
{
  "責務": { "brute_point": "x を含む区間の番号を、全区間を 1 つずつ調べて求める" },
  "処理": [
    "番号の順に区間を見て、lo <= x < hi なら番号を追加する"
  ],
  "引数": {
    "intervals": "半開区間の列",
    "x": "問い合わせる点"
  },
  "戻り値": { "ids": "x を含む区間の番号の昇順の列" },
  "副作用": {},
  "エラー": {},
  "補足": ["interval_tree の結果と比べるための、直接数える正解"]
}
*/
std::vector<std::size_t> brute_point(const intervals_t& intervals, std::int64_t x) {
    std::vector<std::size_t> ids;
    for (std::size_t i = 0; i < intervals.size(); ++i) {
        if (intervals[i].first <= x && x < intervals[i].second) {
            ids.push_back(i);
        }
    }
    return ids;
}

/*
{
  "責務": { "brute_overlap": "[lo, hi) と重なる区間の番号を、全区間を 1 つずつ調べて求める" },
  "処理": [
    "番号の順に区間を見て、区間の lo < hi かつ区間の hi > lo なら番号を追加する"
  ],
  "引数": {
    "intervals": "半開区間の列",
    "lo": "問い合わせ区間の始まり（含む）",
    "hi": "問い合わせ区間の終わり（含まない）"
  },
  "戻り値": { "ids": "[lo, hi) と重なる区間の番号の昇順の列" },
  "副作用": {},
  "エラー": {},
  "補足": ["interval_tree の結果と比べるための、直接数える正解"]
}
*/
std::vector<std::size_t> brute_overlap(const intervals_t& intervals, std::int64_t lo, std::int64_t hi) {
    std::vector<std::size_t> ids;
    for (std::size_t i = 0; i < intervals.size(); ++i) {
        if (intervals[i].first < hi && intervals[i].second > lo) {
            ids.push_back(i);
        }
    }
    return ids;
}

/*
{
  "責務": { "test_random_against_brute": "ランダムな区間の集合で、総当たりの結果と query_point・query_overlap が一致することを検査する" },
  "処理": [
    "固定 seed の乱数で、区間の個数と位置の異なる集合を多数作る",
    "各集合から区間木を構築する",
    "点の問い合わせを、範囲内の各 x について総当たりと比べる",
    "区間の問い合わせを、範囲内の各 [a, b) について総当たりと比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["区間の番号は元の列の添字なので、番号の一致も同時に確かめる"]
}
*/
void test_random_against_brute() {
    // 固定 seed（再現できるように一定にする）
    std::mt19937_64 rng(20261224ULL);
    for (int trial = 0; trial < 300; ++trial) {
        // 区間の個数は 0 を含む小さな値
        const std::int64_t count = random_in(rng, 0, 40);
        intervals_t intervals;
        for (std::int64_t i = 0; i < count; ++i) {
            const std::int64_t lo = random_in(rng, -30, 30);
            const std::int64_t len = random_in(rng, 1, 20);
            intervals.emplace_back(lo, lo + len);
        }
        const jp_interval_tree::interval_tree tree(intervals);

        // 点の問い合わせ（区間の外側も含める）
        for (std::int64_t x = -35; x <= 55; ++x) {
            CHECK(tree.query_point(x) == brute_point(intervals, x));
        }
        // 区間の問い合わせ（a < b の全組み合わせのうち、近いものだけ）
        for (std::int64_t a = -35; a <= 50; ++a) {
            for (std::int64_t b = a + 1; b <= a + 12; ++b) {
                CHECK(tree.query_overlap(a, b) == brute_overlap(intervals, a, b));
            }
        }
    }

    // 区間が多い場合（木の深さが増える）
    intervals_t large;
    for (int i = 0; i < 2000; ++i) {
        const std::int64_t lo = random_in(rng, 0, 100000);
        const std::int64_t len = random_in(rng, 1, 500);
        large.emplace_back(lo, lo + len);
    }
    const jp_interval_tree::interval_tree large_tree(large);
    for (int q = 0; q < 200; ++q) {
        const std::int64_t x = random_in(rng, -10, 100510);
        CHECK(large_tree.query_point(x) == brute_point(large, x));
        const std::int64_t a = random_in(rng, -10, 100510);
        const std::int64_t b = a + random_in(rng, 1, 300);
        CHECK(large_tree.query_overlap(a, b) == brute_overlap(large, a, b));
    }
}

/*
{
  "責務": { "test_half_open_boundary": "区間の端点は含まれない（hi は含まれず、lo は含まれる）ことを検査する" },
  "処理": [
    "[1, 3) の 1 と 2 は含み、3 は含まないことを確認する",
    "[3, 5) は [1, 3) と重ならないことを確認する",
    "[0, 1) は [1, 3) と重ならないことを確認する",
    "[0, 2) と [2, 4) は端点で接するだけなので、それぞれ 1 つだけ重なることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["番号は区間の列の添字（0 始まり）"]
}
*/
void test_half_open_boundary() {
    const jp_interval_tree::interval_tree tree(intervals_t{{1, 3}, {5, 6}});
    CHECK(tree.query_point(0) == std::vector<std::size_t>{});
    CHECK(tree.query_point(1) == std::vector<std::size_t>{0});
    CHECK(tree.query_point(2) == std::vector<std::size_t>{0});
    CHECK(tree.query_point(3) == std::vector<std::size_t>{});
    CHECK(tree.query_point(5) == std::vector<std::size_t>{1});
    CHECK(tree.query_point(6) == std::vector<std::size_t>{});

    CHECK(tree.query_overlap(3, 5) == std::vector<std::size_t>{});
    CHECK(tree.query_overlap(0, 1) == std::vector<std::size_t>{});
    CHECK(tree.query_overlap(0, 2) == std::vector<std::size_t>{0});

    const jp_interval_tree::interval_tree touch(intervals_t{{0, 2}, {2, 4}});
    CHECK(touch.query_overlap(1, 2) == std::vector<std::size_t>{0});
    CHECK(touch.query_overlap(2, 3) == std::vector<std::size_t>{1});
    CHECK(touch.query_point(2) == std::vector<std::size_t>{1});
}

/*
{
  "責務": { "test_empty": "空の集合に対する問い合わせが、空の結果を返すことを検査する" },
  "処理": [
    "区間が 0 個の木を作る",
    "点と区間の問い合わせが空の列を返すことを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["空の列でも構築と問い合わせが例外なく動くことを確かめる"]
}
*/
void test_empty() {
    const jp_interval_tree::interval_tree tree(intervals_t{});
    CHECK(tree.query_point(0).empty());
    CHECK(tree.query_point(-1000000).empty());
    CHECK(tree.query_overlap(0, 10).empty());
    CHECK(tree.query_overlap(-5, -4).empty());
}

/*
{
  "責務": { "test_invalid": "lo < hi でない区間と問い合わせ区間が std::invalid_argument になることを検査する" },
  "処理": [
    "lo == hi の区間で構築すると例外になることを確認する",
    "lo > hi の区間で構築すると例外になることを確認する",
    "lo >= hi の問い合わせ区間を渡すと例外になることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "expect_invalid 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外を投げないことも、正しい区間が通ることの確認として別に検査する"]
}
*/
void test_invalid() {
    const intervals_t same{{5, 5}};
    expect_invalid([&same]() { const jp_interval_tree::interval_tree t(same); }, "lo == hi で構築");

    const intervals_t reversed{{6, 5}};
    expect_invalid([&reversed]() { const jp_interval_tree::interval_tree t(reversed); }, "lo > hi で構築");

    const intervals_t mixed{{1, 2}, {3, 3}};
    expect_invalid([&mixed]() { const jp_interval_tree::interval_tree t(mixed); }, "一部だけ不正な列で構築");

    const jp_interval_tree::interval_tree tree(intervals_t{{1, 2}});
    expect_invalid([&tree]() { static_cast<void>(tree.query_overlap(3, 3)); }, "query_overlap(3, 3)");
    expect_invalid([&tree]() { static_cast<void>(tree.query_overlap(4, 3)); }, "query_overlap(4, 3)");

    // 正しい区間は例外にならない（投げない確認）
    bool threw = false;
    try {
        const jp_interval_tree::interval_tree ok(intervals_t{{-1, 0}});
        static_cast<void>(ok.query_overlap(-1, 0));
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(!threw);
}

/*
{
  "責務": { "test_alias": "日本語の別名と英語名の関数が同じ結果を返すことを検査する" },
  "処理": [
    "区間木で木を作り、英語名の構築と結果を比べる",
    "点を含む区間と query_point の結果を比べる",
    "重なる区間と query_overlap の結果を比べる",
    "不正な区間を区間木に渡すと例外になることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result 経由で検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["別名は inline 関数なので、同じ型の値として使える"]
}
*/
void test_alias() {
    const intervals_t intervals{{0, 4}, {2, 6}, {7, 9}, {3, 3 + 1}};
    const jp_interval_tree::interval_tree english(intervals);
    const jp_interval_tree::interval_tree japanese = jp_interval_tree::区間木(intervals);

    for (std::int64_t x = -1; x <= 10; ++x) {
        CHECK(jp_interval_tree::点を含む区間(japanese, x) == english.query_point(x));
    }
    for (std::int64_t a = -1; a <= 9; ++a) {
        for (std::int64_t b = a + 1; b <= 10; ++b) {
            CHECK(jp_interval_tree::重なる区間(japanese, a, b) == english.query_overlap(a, b));
        }
    }
    expect_invalid([]() { static_cast<void>(jp_interval_tree::区間木(intervals_t{{2, 1}})); }, "区間木で不正な区間");
    expect_invalid([&japanese]() { static_cast<void>(jp_interval_tree::重なる区間(japanese, 2, 2)); }, "重なる区間で不正な問い合わせ");
}

}  // namespace

int main() {
    test_random_against_brute();
    test_half_open_boundary();
    test_empty();
    test_invalid();
    test_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
