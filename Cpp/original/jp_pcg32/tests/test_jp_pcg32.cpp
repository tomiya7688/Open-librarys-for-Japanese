#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_pcg32.hpp"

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
  "戻り値": {},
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
  "責務": { "test_same_seed_same_sequence": "同じ seed と stream から同じ列が出ることを検査する" },
  "処理": [
    "同じ seed と stream の生成器を 2 つ作る",
    "1000 個の値を取り出し、すべて一致することを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_same_seed_same_sequence() {
    jp_pcg32::pcg32 a(42U, 54U);
    jp_pcg32::pcg32 b(42U, 54U);
    bool same = true;
    for (int i = 0; i < 1000; ++i) {
        if (a.next_u32() != b.next_u32()) {
            same = false;
        }
    }
    CHECK(same);
}

/*
{
  "責務": { "test_different_stream": "異なる stream では列が異なることを検査する" },
  "処理": [
    "seed は同じで stream だけ違う 2 つの生成器を作る",
    "先頭 64 個の値に 1 つでも違いがあることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_different_stream() {
    jp_pcg32::pcg32 a(7U, 1U);
    jp_pcg32::pcg32 b(7U, 2U);
    bool differs = false;
    for (int i = 0; i < 64; ++i) {
        if (a.next_u32() != b.next_u32()) {
            differs = true;
        }
    }
    CHECK(differs);
}

/*
{
  "責務": { "test_bounded_range": "bounded の結果が 0 以上 n 未満に収まることを検査する" },
  "処理": [
    "n を 1、2、10、1000、2^32 - 1 と変えて、各 500 回取り出す",
    "すべての値が 0 以上 n 未満であることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["n が 1 のときは必ず 0 になる"]
}
*/
void test_bounded_range() {
    jp_pcg32::pcg32 gen(123U, 456U);
    for (std::uint32_t n : {1U, 2U, 10U, 1000U, 0xFFFFFFFFU}) {
        bool in_range = true;
        for (int i = 0; i < 500; ++i) {
            if (gen.bounded(n) >= n) {
                in_range = false;
            }
        }
        CHECK(in_range);
    }
}

/*
{
  "責務": { "test_bounded_zero_throws": "bounded(0) が std::invalid_argument を投げることを検査する" },
  "処理": [
    "bounded(0) を呼び、std::invalid_argument が投げられることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_bounded_zero_throws() {
    jp_pcg32::pcg32 gen(1U, 1U);
    bool threw = false;
    try {
        (void)gen.bounded(0U);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が本来の関数と同じ結果を返すことを検査する" },
  "処理": [
    "乱数生成 で作った生成器と pcg32 で作った生成器の列を比べる",
    "次の値 と next_u32 の結果を比べる",
    "範囲内の値 と bounded の結果を比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    jp_pcg32::pcg32 plain(99U, 5U);
    jp_pcg32::pcg32 alias = jp_pcg32::乱数生成(99U, 5U);
    bool next_same = true;
    for (int i = 0; i < 200; ++i) {
        if (jp_pcg32::次の値(alias) != plain.next_u32()) {
            next_same = false;
        }
    }
    CHECK(next_same);

    jp_pcg32::pcg32 plain_b(99U, 5U);
    jp_pcg32::pcg32 alias_b = jp_pcg32::乱数生成(99U, 5U);
    bool range_same = true;
    for (int i = 0; i < 200; ++i) {
        if (jp_pcg32::範囲内の値(alias_b, 17U) != plain_b.bounded(17U)) {
            range_same = false;
        }
    }
    CHECK(range_same);
}

/*
{
  "責務": { "test_copy_duplicates_state": "コピーした生成器が元と同じ列を出すことを検査する" },
  "処理": [
    "生成器を進めてからコピーし、両方から値を取り出して比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["状態が 64 ビットのみのため、コピーは状態を複製する"]
}
*/
void test_copy_duplicates_state() {
    jp_pcg32::pcg32 original(2026U, 3U);
    for (int i = 0; i < 10; ++i) {
        (void)original.next_u32();
    }
    jp_pcg32::pcg32 copy = original;
    bool same = true;
    for (int i = 0; i < 100; ++i) {
        if (copy.next_u32() != original.next_u32()) {
            same = false;
        }
    }
    CHECK(same);
}

/*
{
  "責務": { "test_bounded_uniform_rough": "bounded の出現回数が大きく偏らないことを粗く検査する" },
  "処理": [
    "n を 4 として 40000 回取り出し、各値の出現回数を数える",
    "どの値も期待値 10000 の 90 パーセント以上 110 パーセント以下であることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["統計的な粗い検査であり、偏りの厳密な証明ではない"]
}
*/
void test_bounded_uniform_rough() {
    jp_pcg32::pcg32 gen(31415U, 27182U);
    const std::uint32_t n = 4U;
    const int trials = 40000;
    std::vector<int> counts(n, 0);
    for (int i = 0; i < trials; ++i) {
        ++counts[gen.bounded(n)];
    }
    const int expected = trials / static_cast<int>(n);
    bool balanced = true;
    for (int c : counts) {
        if (c < expected * 9 / 10 || c > expected * 11 / 10) {
            balanced = false;
        }
    }
    CHECK(balanced);
}

}  // namespace

int main() {
    test_same_seed_same_sequence();
    test_different_stream();
    test_bounded_range();
    test_bounded_zero_throws();
    test_japanese_aliases();
    test_copy_duplicates_state();
    test_bounded_uniform_rough();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
