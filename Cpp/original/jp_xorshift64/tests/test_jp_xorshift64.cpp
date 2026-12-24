#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_xorshift64.hpp"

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
  "責務": { "sequence": "指定した seed から先頭 n 個の出力を取り出す" },
  "処理": [
    "seed から xorshift64 を作る",
    "next_u64 を n 回呼び、結果を順に入れる"
  ],
  "引数": {
    "seed": "乱数生成器の seed",
    "n": "取り出す個数"
  },
  "戻り値": { "values": "先頭 n 個の出力" },
  "副作用": {},
  "エラー": {},
  "補足": ["同じ seed の系列を比べるための補助"]
}
*/
std::vector<std::uint64_t> sequence(std::uint64_t seed, std::size_t n) {
    jp_xorshift64::xorshift64 gen(seed);
    std::vector<std::uint64_t> values;
    values.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
        values.push_back(gen.next_u64());
    }
    return values;
}

/*
{
  "責務": { "test_same_seed": "同じ seed から同じ系列が得られ、違う seed では系列が変わることを検査する" },
  "処理": [
    "同じ seed の 1000 個の系列を 2 回作って比べる",
    "seed が 1 と 2 の先頭の値が違うことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "CHECK の結果を数える" },
  "エラー": {},
  "補足": []
}
*/
void test_same_seed() {
    CHECK(sequence(12345, 1000) == sequence(12345, 1000));
    CHECK(sequence(1, 16) != sequence(2, 16));
}

/*
{
  "責務": { "test_step_by_hand": "seed 1 の先頭の値を、手で計算した式の結果と照合する" },
  "処理": [
    "x = 1 から 3 段の更新を手で計算すると 0x40822041 になる",
    "next_u64 の先頭の値がそれと一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "CHECK の結果を数える" },
  "エラー": {},
  "補足": [
    "Marsaglia の論文の既知値ではなく、式どおりに計算した値との照合",
    "論文の既知値との照合は未実施（README を参照）"
  ]
}
*/
void test_step_by_hand() {
    // 手計算: 1 ^ (1 << 13) = 0x2001、^ (>> 7) = 0x2041、^ (<< 17) = 0x40822041
    jp_xorshift64::xorshift64 gen(1);
    CHECK(gen.next_u64() == 0x40822041ULL);
}

/*
{
  "責務": { "test_zero_seed": "seed 0 が既定の非零値に補正され、系列が 0 にならないことを検査する" },
  "処理": [
    "seed 0 の系列が、既定値 0x9E3779B97F4A7C15 を seed にした系列と一致することを確かめる",
    "seed 0 の系列を 10000 個取り、どれも 0 でないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "CHECK の結果を数える" },
  "エラー": {},
  "補足": ["状態が 0 のままだと系列が 0 で止まるため、補正が必要"]
}
*/
void test_zero_seed() {
    CHECK(sequence(0, 1000) == sequence(0x9E3779B97F4A7C15ULL, 1000));

    const std::vector<std::uint64_t> zero_seed = sequence(0, 10000);
    bool all_nonzero = true;
    for (std::uint64_t v : zero_seed) {
        if (v == 0) {
            all_nonzero = false;
            break;
        }
    }
    CHECK(all_nonzero);
}

/*
{
  "責務": { "test_nonzero_state": "非零の seed では系列の途中でも 0 が出ないことを検査する" },
  "処理": [
    "seed 1 から 100000 個の値を取り、0 が含まれないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "CHECK の結果を数える" },
  "エラー": {},
  "補足": ["xorshift は非零の状態を非零の状態へ写すため、0 は現れない"]
}
*/
void test_nonzero_state() {
    bool found_zero = false;
    jp_xorshift64::xorshift64 gen(1);
    for (std::size_t i = 0; i < 100000; ++i) {
        if (gen.next_u64() == 0) {
            found_zero = true;
            break;
        }
    }
    CHECK(!found_zero);
}

/*
{
  "責務": { "test_japanese_alias": "日本語の別名 シフトXOR乱数64 が xorshift64 と同じ系列を出すことを検査する" },
  "処理": [
    "同じ seed の xorshift64 と シフトXOR乱数64 の系列を 1000 個ずつ取り、一致を確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "CHECK の結果を数える" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_alias() {
    jp_xorshift64::シフトXOR乱数64 gen(987654321ULL);
    std::vector<std::uint64_t> alias_values;
    for (std::size_t i = 0; i < 1000; ++i) {
        alias_values.push_back(gen.next_u64());
    }
    CHECK(alias_values == sequence(987654321ULL, 1000));
}

}  // namespace

/*
{
  "責務": { "main": "xorshift64 ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "同じ seed の系列、手計算の照合、seed 0 の補正、非零性、日本語の別名の検査を順に実行する",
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
    test_same_seed();
    test_step_by_hand();
    test_zero_seed();
    test_nonzero_state();
    test_japanese_alias();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
