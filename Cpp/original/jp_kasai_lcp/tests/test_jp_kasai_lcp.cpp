#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_kasai_lcp.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_result": "1 件の検査の結果を数え、失敗なら検査名を標準エラーへ表示する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を 1 増やし、検査名と行番号を表示する"
  ],
  "引数": {
    "ok": "検査する条件の値",
    "expr": "検査した式の文字列",
    "line": "検査した行番号"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロと CHECK_THROW マクロから呼ばれる"]
}
*/
void check_result(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (line %d)\n", expr, line);
    }
}

/*
{
  "責務": { "check_throws": "式が std::invalid_argument を投げるかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "式を実行し、std::invalid_argument を投げれば成功とする",
    "投げない、または別の例外なら失敗数を 1 増やす"
  ],
  "引数": {
    "thrown": "std::invalid_argument が投げられたかの値",
    "expr": "検査した式の文字列",
    "line": "検査した行番号"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["例外の判定は CHECK_THROW マクロの中で行う"]
}
*/
void check_throws(bool thrown, const char* expr, int line) {
    check_result(thrown, expr, line);
}

// 条件 cond が真であることを検査する
#define CHECK(cond) check_result(static_cast<bool>(cond), #cond, __LINE__)

// 式 expr が std::invalid_argument を投げることを検査する
#define CHECK_THROW(expr)                                             \
    do {                                                              \
        bool thrown_ = false;                                         \
        try {                                                         \
            static_cast<void>(expr);                                  \
        } catch (const std::invalid_argument&) {                      \
            thrown_ = true;                                           \
        } catch (...) {                                               \
        }                                                             \
        check_throws(thrown_, #expr, __LINE__);                       \
    } while (0)

/*
{
  "責務": { "naive_suffix_array": "接尾辞を文字列比較で並べ替え、テスト用の接尾辞配列を作る" },
  "処理": [
    "0 から text の大きさ - 1 までの開始位置の配列を作る",
    "各開始位置の接尾辞を std::string_view で比べ、辞書順に並べ替える"
  ],
  "引数": {
    "text": "対象の文字列"
  },
  "戻り値": { "suffix_array": "辞書順に並べた接尾辞の開始位置の配列" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "計算量は O(n^2 log n) 程度なので、小さな入力の基準にだけ使う",
    "std::char_traits<char> の比較は符号なしとして行われるため、0xFF を含む入力でも順序が正しい"
  ]
}
*/
std::vector<std::size_t> naive_suffix_array(std::string_view text) {
    // 開始位置 0 から text の大きさ - 1 までを並べた配列
    std::vector<std::size_t> suffix_array(text.size());
    for (std::size_t i = 0; i < suffix_array.size(); ++i) {
        suffix_array[i] = i;
    }
    // 接尾辞の内容で辞書順に並べ替える
    std::sort(suffix_array.begin(), suffix_array.end(), [text](std::size_t a, std::size_t b) {
        return text.substr(a) < text.substr(b);
    });
    return suffix_array;
}

/*
{
  "責務": { "brute_lcp": "隣り合う接尾辞を 1 文字ずつ直接比べ、LCP の正解を作る" },
  "処理": [
    "lcp[0] は 0 とする",
    "r 番目と r - 1 番目の接尾辞を先頭から比べ、一致する長さを数える"
  ],
  "引数": {
    "text": "元の文字列",
    "suffix_array": "text の接尾辞配列（大きさが text と一致し、順列であること）"
  },
  "戻り値": { "lcp": "総当たりで求めた LCP 配列" },
  "副作用": {},
  "エラー": {},
  "補足": ["計算量は O(n^2) なので、小さな入力の検査にだけ使う"]
}
*/
std::vector<std::size_t> brute_lcp(std::string_view text, const std::vector<std::size_t>& suffix_array) {
    std::vector<std::size_t> lcp(text.size(), 0);
    for (std::size_t r = 1; r < suffix_array.size(); ++r) {
        const std::string_view a = text.substr(suffix_array[r - 1]);
        const std::string_view b = text.substr(suffix_array[r]);
        std::size_t k = 0;
        while (k < a.size() && k < b.size() && a[k] == b[k]) {
            ++k;
        }
        lcp[r] = k;
    }
    return lcp;
}

/*
{
  "責務": { "test_known_examples": "既知の文字列で、接尾辞配列から LCP を求めた結果を正解と比べる" },
  "処理": [
    "banana と東京都東京について、naive_suffix_array の接尾辞配列から kasai_lcp を求める",
    "得た LCP を、手で求めた正解と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["banana の正解は、接尾辞配列 {5, 3, 1, 0, 4, 2} に対して LCP {0, 1, 3, 0, 0, 2}"]
}
*/
void test_known_examples() {
    const std::string_view banana = "banana";
    const std::vector<std::size_t> sa = naive_suffix_array(banana);
    CHECK(sa == (std::vector<std::size_t>{5, 3, 1, 0, 4, 2}));
    CHECK(jp_kasai_lcp::kasai_lcp(banana, sa) == (std::vector<std::size_t>{0, 1, 3, 0, 0, 2}));

    const std::string_view japanese = "東京都東京";
    const std::vector<std::size_t> sa_jp = naive_suffix_array(japanese);
    CHECK(jp_kasai_lcp::kasai_lcp(japanese, sa_jp) == brute_lcp(japanese, sa_jp));
}

/*
{
  "責務": { "test_empty_and_single": "空の文字列と 1 文字の文字列の境界を検査する" },
  "処理": [
    "空の文字列は空の配列を返す",
    "1 文字の文字列は {0} を返す"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_empty_and_single() {
    const std::vector<std::size_t> empty_sa;
    CHECK(jp_kasai_lcp::kasai_lcp("", empty_sa).empty());
    const std::vector<std::size_t> one_sa = naive_suffix_array("x");
    CHECK(jp_kasai_lcp::kasai_lcp("x", one_sa) == (std::vector<std::size_t>{0}));
}

/*
{
  "責務": { "test_random_against_brute": "乱数で作った文字列について、Kasai 法の結果を総当たりの結果と比べる" },
  "処理": [
    "固定の乗数で乱数を作り、短い文字列を多数作る",
    "各文字列の接尾辞配列を naive_suffix_array で求める",
    "kasai_lcp の結果を brute_lcp の結果と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["種を固定しているので、失敗したときに同じ入力で再現できる"]
}
*/
void test_random_against_brute() {
    // 再現しやすくするため、種を固定する
    std::mt19937 rng(20261223u);
    // 文字の種類は 2 文字と 3 文字（繰り返しが多くなり、一致長の検査が厚くなる）
    for (int trial = 0; trial < 300; ++trial) {
        const std::size_t alphabet = (trial % 2 == 0) ? 2 : 3;
        const std::size_t length = static_cast<std::size_t>(rng() % 40);
        std::string text;
        for (std::size_t i = 0; i < length; ++i) {
            text.push_back(static_cast<char>('a' + rng() % alphabet));
        }
        const std::vector<std::size_t> sa = naive_suffix_array(text);
        CHECK(jp_kasai_lcp::kasai_lcp(text, sa) == brute_lcp(text, sa));
    }
}

/*
{
  "責務": { "test_errors": "大きさ違い・範囲外・重複の接尾辞配列を、std::invalid_argument で拒むかを検査する" },
  "処理": [
    "text より短い、長い接尾辞配列を拒むことを確かめる",
    "範囲外の値を含む配列を拒むことを確かめる",
    "同じ値が重複する配列を拒むことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_errors() {
    const std::string_view text = "banana";
    CHECK_THROW(jp_kasai_lcp::kasai_lcp(text, std::vector<std::size_t>{5, 3, 1, 0, 4}));
    CHECK_THROW(jp_kasai_lcp::kasai_lcp(text, std::vector<std::size_t>{5, 3, 1, 0, 4, 2, 0}));
    CHECK_THROW(jp_kasai_lcp::kasai_lcp(text, std::vector<std::size_t>{5, 3, 1, 0, 4, 6}));
    CHECK_THROW(jp_kasai_lcp::kasai_lcp(text, std::vector<std::size_t>{5, 3, 1, 0, 3, 2}));
    CHECK_THROW(jp_kasai_lcp::kasai_lcp("", std::vector<std::size_t>{0}));
}

/*
{
  "責務": { "test_nul_and_high_bytes": "NUL と 0xFF を含むバイト列で、LCP が総当たりと一致するかを検査する" },
  "処理": [
    "NUL と 0xFF を含む文字列を作る",
    "接尾辞配列を naive_suffix_array で求め、kasai_lcp の結果を総当たりの結果と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["符号付き char として比べると順序が崩れるため、0xFF を含めて確かめる"]
}
*/
void test_nul_and_high_bytes() {
    const std::string s("a\0\xff" "b\0\xfe", 6);
    const std::vector<std::size_t> sa = naive_suffix_array(s);
    CHECK(jp_kasai_lcp::kasai_lcp(s, sa) == brute_lcp(s, sa));
}

}  // namespace

/*
{
  "責務": { "main": "LCP ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "既知の例、空と 1 文字、乱数との比較、エラー、バイト列の検査を順に実行する",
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
    test_known_examples();
    test_empty_and_single();
    test_random_against_brute();
    test_errors();
    test_nul_and_high_bytes();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
