#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "jp_bwt.hpp"

namespace {

// 実行した検査の数
int g_checks = 0;
// 失敗した検査の数
int g_failures = 0;

/*
{
  "責務": { "check_true": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、場所を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "where": "失敗時に表示する場所（マクロの __LINE__ など）"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に場所を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_true(bool ok, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: test_jp_bwt.cpp:%d\n", line);
    }
}

}  // namespace

// 条件式を検査するマクロ（失敗時は行番号を表示する）
#define CHECK(cond) check_true((cond), __LINE__)

// 式が std::out_of_range を投げることを検査するマクロ
#define CHECK_OUT_OF_RANGE(expr)                                  \
    do {                                                          \
        bool thrown_out_of_range = false;                         \
        try {                                                     \
            (void)(expr);                                         \
        } catch (const std::out_of_range&) {                      \
            thrown_out_of_range = true;                           \
        } catch (...) {                                           \
            thrown_out_of_range = false;                          \
        }                                                         \
        check_true(thrown_out_of_range, __LINE__);                \
    } while (0)

namespace {

/*
{
  "責務": { "naive_bwt": "巡回シフトを全部作って並べる素朴な方法で、前向き変換の正解を作る" },
  "処理": [
    "各開始位置の巡回シフトを文字列として作る",
    "巡回シフトと開始位置の組を並べ替える（同じ巡回シフトは開始位置順）",
    "並んだ順に最後のバイトを取り、主インデックスを求める"
  ],
  "引数": {
    "text": "変換する文字列"
  },
  "戻り値": { "result": "正解の変換結果（last と primary）" },
  "副作用": {},
  "エラー": {},
  "補足": ["小さな入力の検査専用。計算量は O(n^2 log n)"]
}
*/
jp_bwt::bwt_result naive_bwt(const std::string& text) {
    const std::size_t n = text.size();
    // 巡回シフトと開始位置の組
    std::vector<std::pair<std::string, std::size_t>> rows;
    for (std::size_t i = 0; i < n; ++i) {
        rows.emplace_back(text.substr(i) + text.substr(0, i), i);
    }
    std::sort(rows.begin(), rows.end());
    jp_bwt::bwt_result result{std::string(n, '\0'), 0};
    for (std::size_t r = 0; r < n; ++r) {
        result.last[r] = text[(rows[r].second + n - 1) % n];
        if (rows[r].second == 0) {
            result.primary = r;
        }
    }
    return result;
}

/*
{
  "責務": { "test_banana": "banana の既知の変換結果と、その逆変換を検査する" },
  "処理": [
    "banana の前向き変換が nnbaaa と主インデックス 3 になるかを検査する",
    "nnbaaa と 3 から banana に戻るかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["banana の巡回シフト: abanan, anaban, ananab, banana, nabana, nanaba"]
}
*/
void test_banana() {
    const jp_bwt::bwt_result r = jp_bwt::bwt_forward("banana");
    CHECK(r.last == "nnbaaa");
    CHECK(r.primary == 3);
    CHECK(jp_bwt::bwt_inverse("nnbaaa", 3) == "banana");
}

/*
{
  "責務": { "test_edge_cases": "空文字列・1 文字・同じ文字の繰り返しの扱いを検査する" },
  "処理": [
    "空文字列の前向き変換が空と主インデックス 0 になるかを検査する",
    "空文字列の逆変換が空になり、0 以外の primary で例外になるかを検査する",
    "1 文字と aaaa（同じ巡回シフトが並ぶ場合）の結果を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["aaaa の各巡回シフトは同じなので、開始位置順に並ぶ"]
}
*/
void test_edge_cases() {
    const jp_bwt::bwt_result e = jp_bwt::bwt_forward("");
    CHECK(e.last.empty());
    CHECK(e.primary == 0);
    CHECK(jp_bwt::bwt_inverse("", 0).empty());
    CHECK_OUT_OF_RANGE(jp_bwt::bwt_inverse("", 1));

    const jp_bwt::bwt_result one = jp_bwt::bwt_forward("a");
    CHECK(one.last == "a");
    CHECK(one.primary == 0);
    CHECK(jp_bwt::bwt_inverse("a", 0) == "a");

    const jp_bwt::bwt_result same = jp_bwt::bwt_forward("aaaa");
    CHECK(same.last == "aaaa");
    CHECK(same.primary == 0);
    CHECK(jp_bwt::bwt_inverse("aaaa", 0) == "aaaa");
}

/*
{
  "責務": { "test_invalid_primary": "primary が範囲外のとき std::out_of_range になるかを検査する" },
  "処理": [
    "banana（大きさ 6）で primary を 6 と大きな値にした逆変換を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_invalid_primary() {
    CHECK_OUT_OF_RANGE(jp_bwt::bwt_inverse("nnbaaa", 6));
    CHECK_OUT_OF_RANGE(jp_bwt::bwt_inverse("nnbaaa", 100));
}

/*
{
  "責務": { "test_utf8_and_binary": "UTF-8 の日本語と NUL・0xFF を含むバイト列を往復させて検査する" },
  "処理": [
    "東京都東京の変換結果を素朴な方法の結果と比べる",
    "東京都東京と、NUL と 0xFF を含むバイト列が逆変換で元に戻るかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["日本語は 3 バイトとして扱う（文字単位ではない）"]
}
*/
void test_utf8_and_binary() {
    const std::string tokyo = "東京都東京";
    const jp_bwt::bwt_result r = jp_bwt::bwt_forward(tokyo);
    const jp_bwt::bwt_result expected = naive_bwt(tokyo);
    CHECK(r.last == expected.last);
    CHECK(r.primary == expected.primary);
    CHECK(jp_bwt::bwt_inverse(r.last, r.primary) == tokyo);

    const std::string binary{'\0', '\xff', '\0', 'a', '\xff', '\0'};
    const jp_bwt::bwt_result b = jp_bwt::bwt_forward(binary);
    CHECK(b.last == naive_bwt(binary).last);
    CHECK(jp_bwt::bwt_inverse(b.last, b.primary) == binary);
}

/*
{
  "責務": { "test_against_naive": "ランダムな短い文字列で、素朴な方法と前向き変換の結果を比べる" },
  "処理": [
    "固定の乱数種で、小さなアルファベットの文字列を 300 個作る",
    "各文字列の last と primary が素朴な方法の結果と一致するかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["同じ文字が多い入力で、同じ巡回シフトの並びも確かめる"]
}
*/
void test_against_naive() {
    std::mt19937 rng(20261223u);
    // 同じ文字が多く出るように、小さなアルファベットを使う
    const std::string alphabet{'a', 'b', '\0', '\xff'};
    std::uniform_int_distribution<std::size_t> length_dist(0, 24);
    std::uniform_int_distribution<std::size_t> pick(0, alphabet.size() - 1);
    for (int t = 0; t < 300; ++t) {
        const std::size_t n = length_dist(rng);
        std::string text;
        for (std::size_t i = 0; i < n; ++i) {
            text.push_back(alphabet[pick(rng)]);
        }
        const jp_bwt::bwt_result got = jp_bwt::bwt_forward(text);
        const jp_bwt::bwt_result want = naive_bwt(text);
        CHECK(got.last == want.last);
        CHECK(got.primary == want.primary);
    }
}

/*
{
  "責務": { "test_round_trip": "ランダムな文字列で、前向き変換の後に逆変換すると元に戻るかを検査する" },
  "処理": [
    "固定の乱数種で、長さ 0 から 200 までの文字列を 300 個作る（全バイト値を含む）",
    "前向き変換の後に逆変換し、元の文字列に戻るかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_round_trip() {
    std::mt19937 rng(7u);
    std::uniform_int_distribution<std::size_t> length_dist(0, 200);
    std::uniform_int_distribution<int> byte_dist(0, 255);
    for (int t = 0; t < 300; ++t) {
        const std::size_t n = length_dist(rng);
        std::string text;
        for (std::size_t i = 0; i < n; ++i) {
            text.push_back(static_cast<char>(byte_dist(rng)));
        }
        const jp_bwt::bwt_result r = jp_bwt::bwt_forward(text);
        CHECK(r.last.size() == text.size());
        CHECK(jp_bwt::bwt_inverse(r.last, r.primary) == text);
    }
}

}  // namespace

int main() {
    test_banana();
    test_edge_cases();
    test_invalid_primary();
    test_utf8_and_binary();
    test_against_naive();
    test_round_trip();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
