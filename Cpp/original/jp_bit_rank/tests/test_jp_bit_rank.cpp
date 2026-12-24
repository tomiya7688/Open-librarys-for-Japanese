#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_bit_rank.hpp"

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
  "責務": { "brute_rank1": "位置 i までの 1 の個数を、1 ビットずつ数えて求める" },
  "処理": [
    "位置 0 から i - 1 まで順に、true の個数を数える"
  ],
  "引数": {
    "bits": "元のビット列",
    "i": "数える範囲の終わり（含まない）"
  },
  "戻り値": { "count": "位置 0 から i - 1 までの 1 の個数" },
  "副作用": {},
  "エラー": {},
  "補足": ["bit_rank の結果と比べるための、直接数える正解"]
}
*/
std::size_t brute_rank1(const std::vector<bool>& bits, std::size_t i) {
    std::size_t count = 0;
    for (std::size_t p = 0; p < i; ++p) {
        if (bits[p]) {
            ++count;
        }
    }
    return count;
}

/*
{
  "責務": { "brute_select1": "k 番目（0 始まり）の 1 の位置を、先頭から数えて求める" },
  "処理": [
    "先頭から順に true を探し、k 個目の true の位置を返す"
  ],
  "引数": {
    "bits": "元のビット列",
    "k": "求める 1 の順番（0 始まり）"
  },
  "戻り値": { "position": "k 番目の 1 の位置。無ければ bits.size()" },
  "副作用": {},
  "エラー": {},
  "補足": ["bit_rank の結果と比べるための、直接数える正解"]
}
*/
std::size_t brute_select1(const std::vector<bool>& bits, std::size_t k) {
    std::size_t found = 0;
    for (std::size_t p = 0; p < bits.size(); ++p) {
        if (bits[p]) {
            if (found == k) {
                return p;
            }
            ++found;
        }
    }
    return bits.size();
}

/*
{
  "責務": { "compare_all": "bit_rank の rank1 と select1 を、総当たりの結果と全部比べる" },
  "処理": [
    "rank1 を位置 0 から長さまで、すべて brute_rank1 と比べる",
    "select1 を 1 の順番 0 から個数 - 1 まで、すべて brute_select1 と比べる",
    "範囲外の呼び出しが std::out_of_range になることを確かめる"
  ],
  "引数": {
    "bits": "検査するビット列",
    "label": "失敗時に表示する検査の名前の基になる文字列"
  },
  "戻り値": [],
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["長さ 0 や、ブロック境界（63・64・65・128）の列にも使う"]
}
*/
void compare_all(const std::vector<bool>& bits, const std::string& label) {
    const jp_bit_rank::bit_rank rank(bits);
    CHECK(rank.size() == bits.size());
    // rank1 は位置 0 から長さまで、すべての位置を比べる
    bool rank_ok = true;
    for (std::size_t i = 0; i <= bits.size(); ++i) {
        if (rank.rank1(i) != brute_rank1(bits, i)) {
            rank_ok = false;
        }
    }
    check_result(rank_ok, label + ": rank1 が総当たりと一致する");
    // select1 は 1 の順番ごとに比べる
    const std::size_t ones = brute_rank1(bits, bits.size());
    CHECK(rank.ones() == ones);
    bool select_ok = true;
    for (std::size_t k = 0; k < ones; ++k) {
        if (rank.select1(k) != brute_select1(bits, k)) {
            select_ok = false;
        }
    }
    check_result(select_ok, label + ": select1 が総当たりと一致する");
    // select1(rank1(i)) は、i より前の最後の 1 を指す（rank1 と select1 の対応）
    bool inverse_ok = true;
    for (std::size_t i = 0; i < bits.size(); ++i) {
        if (bits[i] && rank.select1(rank.rank1(i)) != i) {
            inverse_ok = false;
        }
    }
    check_result(inverse_ok, label + ": select1(rank1(i)) が 1 の位置と一致する");
}

/*
{
  "責務": { "test_fixed_patterns": "長さ 0・全部 0・全部 1・ブロック境界の固定の列を検査する" },
  "処理": [
    "長さ 0 の列で rank1(0) が 0 になり、select1(0) が範囲外になることを確かめる",
    "全部 0 と全部 1 の列を総当たりと比べる",
    "63・64・65・128・129 ビットの列を、交互や周期の並びで比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_fixed_patterns() {
    // 長さ 0 の列
    const std::vector<bool> empty;
    compare_all(empty, "empty");
    const jp_bit_rank::bit_rank empty_rank(empty);
    CHECK(empty_rank.rank1(0) == 0);
    CHECK(empty_rank.ones() == 0);
    bool empty_select_threw = false;
    try {
        (void)empty_rank.select1(0);
    } catch (const std::out_of_range&) {
        empty_select_threw = true;
    }
    CHECK(empty_select_threw);

    // 全部 0 と全部 1 の列
    for (std::size_t n : {1U, 63U, 64U, 65U, 128U, 129U, 200U}) {
        compare_all(std::vector<bool>(n, false), "all0 n=" + std::to_string(n));
        compare_all(std::vector<bool>(n, true), "all1 n=" + std::to_string(n));
    }

    // 周期的な並び（1 つおき・3 つおき）
    for (std::size_t n : {63U, 64U, 65U, 128U, 129U}) {
        std::vector<bool> alt(n);
        std::vector<bool> tri(n);
        for (std::size_t i = 0; i < n; ++i) {
            alt[i] = (i % 2 == 0);
            tri[i] = (i % 3 == 0);
        }
        compare_all(alt, "alt n=" + std::to_string(n));
        compare_all(tri, "tri n=" + std::to_string(n));
    }
}

/*
{
  "責務": { "test_random_patterns": "乱数で作った列を、総当たりの結果と比べる" },
  "処理": [
    "固定の乗数で乱数の生成器を作り、長さと 1 の割合を変えた列を作る",
    "各列を compare_all で比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["乱数の種を固定して、結果を毎回同じにする"]
}
*/
void test_random_patterns() {
    // 種を固定した生成器（再現性のため）
    std::mt19937 engine(20261223U);
    for (int round = 0; round < 60; ++round) {
        // 長さは 0 から 700 の間
        const std::size_t n = static_cast<std::size_t>(engine() % 701U);
        // 1 になる割合を、0 から 100 のパーセントで決める
        const std::uint32_t percent = engine() % 101U;
        std::vector<bool> bits(n);
        for (std::size_t i = 0; i < n; ++i) {
            bits[i] = (engine() % 100U) < percent;
        }
        compare_all(bits, "random round=" + std::to_string(round));
    }
}

/*
{
  "責務": { "test_errors": "範囲外の rank1 と select1 が std::out_of_range を投げることを検査する" },
  "処理": [
    "長さより大きい rank1 の位置で例外が出ることを確かめる",
    "1 の総数以上の select1 の順番で例外が出ることを確かめる",
    "全部 0 の列の select1 で例外が出ることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_errors() {
    const std::vector<bool> bits = {true, false, true, true, false};
    const jp_bit_rank::bit_rank rank(bits);

    bool rank_threw = false;
    try {
        (void)rank.rank1(bits.size() + 1);
    } catch (const std::out_of_range&) {
        rank_threw = true;
    }
    CHECK(rank_threw);

    bool select_threw = false;
    try {
        (void)rank.select1(3);  // 1 の総数は 3 なので、順番 3 は範囲外
    } catch (const std::out_of_range&) {
        select_threw = true;
    }
    CHECK(select_threw);

    const jp_bit_rank::bit_rank zeros(std::vector<bool>(100, false));
    bool zero_select_threw = false;
    try {
        (void)zeros.select1(0);
    } catch (const std::out_of_range&) {
        zero_select_threw = true;
    }
    CHECK(zero_select_threw);
    // 全部 0 の列でも rank1 は境界まで 0 を返す
    CHECK(zeros.rank1(100) == 0);
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が、本来の関数と同じ結果を返すことを検査する" },
  "処理": [
    "構築で作った bit_rank に対し、一の個数と k番目の一を呼ぶ",
    "本来の rank1 と select1 の結果と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::vector<bool> bits = {false, true, true, false, true, false, false, true};
    const jp_bit_rank::bit_rank rank = jp_bit_rank::構築(bits);
    CHECK(rank.ones() == 4);
    bool same = true;
    for (std::size_t i = 0; i <= bits.size(); ++i) {
        if (jp_bit_rank::一の個数(rank, i) != rank.rank1(i)) {
            same = false;
        }
    }
    check_result(same, "一の個数 が rank1 と一致する");
    same = true;
    for (std::size_t k = 0; k < rank.ones(); ++k) {
        if (jp_bit_rank::k番目の一(rank, k) != rank.select1(k)) {
            same = false;
        }
    }
    check_result(same, "k番目の一 が select1 と一致する");
}

}  // namespace

/*
{
  "責務": { "main": "bit_rank ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "固定の列、乱数の列、範囲外のエラー、日本語の別名の検査を順に実行する",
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
    test_errors();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
