#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_suffix_array.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名を標準エラーに表示する"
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
  "補足": []
}
*/
void expect_true(bool ok, const std::string& label) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label.c_str());
    }
}

/*
{
  "責務": { "expect_eq_vec": "2 つの配列が一致するかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "大きさと各要素が一致しなければ失敗数を増やし、両方を標準エラーに表示する"
  ],
  "引数": {
    "actual": "実際の配列",
    "expected": "期待する配列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_eq_vec(const std::vector<std::size_t>& actual,
                   const std::vector<std::size_t>& expected,
                   const std::string& label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（大きさ %zu / 期待 %zu）\n", label.c_str(), actual.size(), expected.size());
    }
}

/*
{
  "責務": { "brute_sa": "全部の接尾辞を並べ替えて、接尾辞配列の正解を作る" },
  "処理": [
    "各開始位置の接尾辞を、文字列として比べて並べ替える",
    "並べ替えた開始位置の列を返す"
  ],
  "引数": {
    "s": "元の文字列"
  },
  "戻り値": { "sa": "接尾辞の開始位置を辞書順に並べた、比較による正解の配列" },
  "副作用": {},
  "エラー": {},
  "補足": ["小さな文字列の検査に使う。計算量は遅いが、結果は定義どおり"]
}
*/
std::vector<std::size_t> brute_sa(std::string_view s) {
    std::vector<std::size_t> sa(s.size());
    for (std::size_t i = 0; i < s.size(); ++i) {
        sa[i] = i;
    }
    std::sort(sa.begin(), sa.end(), [s](std::size_t a, std::size_t b) {
        return s.substr(a) < s.substr(b);
    });
    return sa;
}

/*
{
  "責務": { "brute_lcp": "隣り合う接尾辞の最長共通接頭辞を、1 文字ずつ直接比べて求める" },
  "処理": [
    "lcp[0] は 0 とする",
    "sa[r - 1] と sa[r] の接尾辞を、先頭から 1 バイトずつ比べて一致の長さを数える"
  ],
  "引数": {
    "s": "元の文字列",
    "sa": "接尾辞配列"
  },
  "戻り値": { "lcp": "隣り合う接尾辞の最長共通接頭辞の長さの配列" },
  "副作用": {},
  "エラー": {},
  "補足": ["build_lcp の結果と比べるための、直接比較による正解"]
}
*/
std::vector<std::size_t> brute_lcp(std::string_view s, const std::vector<std::size_t>& sa) {
    std::vector<std::size_t> lcp(s.size(), 0);
    for (std::size_t r = 1; r < sa.size(); ++r) {
        std::size_t h = 0;
        while (sa[r - 1] + h < s.size() && sa[r] + h < s.size() && s[sa[r - 1] + h] == s[sa[r] + h]) {
            ++h;
        }
        lcp[r] = h;
    }
    return lcp;
}

/*
{
  "責務": { "expect_throws_invalid": "処理が std::invalid_argument を投げることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "関数を実行し、std::invalid_argument が投げられれば成功とする",
    "投げられない、または別の例外なら失敗数を増やす"
  ],
  "引数": {
    "fn": "実行する処理",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["std::invalid_argument 以外の例外は、規則に反するため失敗として扱う"]
}
*/
template <typename Fn>
void expect_throws_invalid(Fn fn, const std::string& label) {
    ++g_checks;
    try {
        fn();
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（例外が投げられなかった）\n", label.c_str());
    } catch (const std::invalid_argument&) {
        // 期待どおり
    } catch (...) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（別の例外が投げられた）\n", label.c_str());
    }
}

/*
{
  "責務": { "test_fixed_examples": "手で確かめた小さな例で、接尾辞配列・LCP・検索を検査する" },
  "処理": [
    "banana の接尾辞配列と LCP が既知の値と一致するかを検査する",
    "空文字列の結果が空になるかを検査する",
    "空のパターンが含まれると判定されるかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["banana の接尾辞: 5 a, 3 ana, 1 anana, 0 banana, 4 na, 2 nana"]
}
*/
void test_fixed_examples() {
    const std::string_view banana = "banana";
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(banana);
    expect_eq_vec(sa, {5, 3, 1, 0, 4, 2}, "banana の接尾辞配列");
    expect_eq_vec(jp_suffix_array::build_lcp(banana, sa), {0, 1, 3, 0, 0, 2}, "banana の LCP");

    const std::string_view empty = "";
    expect_eq_vec(jp_suffix_array::build_suffix_array(empty), {}, "空文字列の接尾辞配列");
    expect_eq_vec(jp_suffix_array::build_lcp(empty, {}), {}, "空文字列の LCP");
    expect_true(jp_suffix_array::contains(empty, {}, ""), "空文字列に空のパターンは含まれる");
    expect_true(!jp_suffix_array::contains(empty, {}, "a"), "空文字列に a は含まれない");
}

/*
{
  "責務": { "test_contains_fixed": "banana に対する部分文字列の有無を、既知の答えで検査する" },
  "処理": [
    "含まれる部分文字列（先頭・途中・末尾）が true になるかを検査する",
    "含まれない部分文字列が false になるかを検査する",
    "パターンが文字列より長い場合が false になるかを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_contains_fixed() {
    const std::string_view banana = "banana";
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(banana);
    expect_true(jp_suffix_array::contains(banana, sa, "ban"), "ban は含まれる");
    expect_true(jp_suffix_array::contains(banana, sa, "nan"), "nan は含まれる");
    expect_true(jp_suffix_array::contains(banana, sa, "a"), "a は含まれる");
    expect_true(jp_suffix_array::contains(banana, sa, "banana"), "全体は含まれる");
    expect_true(!jp_suffix_array::contains(banana, sa, "bad"), "bad は含まれない");
    expect_true(!jp_suffix_array::contains(banana, sa, "bananas"), "文字列より長いパターンは含まれない");
    expect_true(!jp_suffix_array::contains(banana, sa, "nb"), "nb は含まれない");
}

/*
{
  "責務": { "test_japanese": "UTF-8 の日本語を含む文字列で、接尾辞配列・LCP・検索を正解と比べる" },
  "処理": [
    "「東京都東京」の接尾辞配列が、比較による正解と一致するかを検査する",
    "LCP が直接比較の結果と一致するかを検査する",
    "「東京」が含まれ、「京都東」の途中のバイトは含まれない（バイト単位）ことを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["UTF-8 は 1 文字が複数バイトのため、バイト単位の扱いを確かめる"]
}
*/
void test_japanese() {
    const std::string_view text = "東京都東京";
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(text);
    expect_eq_vec(sa, brute_sa(text), "日本語の接尾辞配列");
    expect_eq_vec(jp_suffix_array::build_lcp(text, sa), brute_lcp(text, sa), "日本語の LCP");
    expect_true(jp_suffix_array::contains(text, sa, "東京"), "東京は含まれる");
    expect_true(jp_suffix_array::contains(text, sa, "京都"), "京都は含まれる");
    // 大阪は 1 文字も含まれないため、false になることを確かめる
    expect_true(!jp_suffix_array::contains(text, sa, "大阪"), "大阪は含まれない");
}

/*
{
  "責務": { "test_random_against_brute": "乱数で作った多数の文字列で、接尾辞配列・LCP・検索を正解と比べる" },
  "処理": [
    "固定の種で線形合同法の乱数を作り、文字種 1〜4 と 256 の文字列を生成する",
    "各文字列について、接尾辞配列・LCP を正解と比べる",
    "部分文字列と、その周辺の文字列で contains の結果を正解（find）と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["文字種を絞ると同じ接頭辞が長く続き、倍加法の繰り返しを多く通す"]
}
*/
void test_random_against_brute() {
    // 再現できるように固定の種を使う（線形合同法）
    std::uint32_t seed = 12345u;
    auto next = [&seed]() -> std::uint32_t {
        seed = seed * 1103515245u + 12345u;
        return (seed >> 16) & 0x7fffu;
    };
    const std::size_t alphabets[] = {1, 2, 3, 4, 256};
    for (std::size_t alphabet : alphabets) {
        for (std::size_t len = 0; len <= 40; ++len) {
            for (int trial = 0; trial < 5; ++trial) {
                std::string s(len, '\0');
                for (std::size_t i = 0; i < len; ++i) {
                    s[i] = static_cast<char>(next() % alphabet);
                }
                const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(s);
                expect_eq_vec(sa, brute_sa(s), "乱数文字列の接尾辞配列");
                expect_eq_vec(jp_suffix_array::build_lcp(s, sa), brute_lcp(s, sa), "乱数文字列の LCP");
                // 全部の部分文字列を探す
                for (std::size_t b = 0; b < len; ++b) {
                    for (std::size_t e = b + 1; e <= len; ++e) {
                        const std::string_view pat = std::string_view(s).substr(b, e - b);
                        expect_true(jp_suffix_array::contains(s, sa, pat), "部分文字列は必ず見つかる");
                    }
                }
                // 乱数で作った、含まれるかどうか分からないパターンを正解（find）と比べる
                for (int q = 0; q < 10; ++q) {
                    const std::size_t plen = 1 + next() % 4;
                    std::string pat(plen, '\0');
                    for (std::size_t i = 0; i < plen; ++i) {
                        pat[i] = static_cast<char>(next() % alphabet);
                    }
                    const bool expected = s.find(pat) != std::string::npos;
                    expect_true(jp_suffix_array::contains(s, sa, pat) == expected, "contains は find と一致する");
                }
            }
        }
    }
}

/*
{
  "責務": { "test_errors": "sa の大きさや値が規則に反するとき、std::invalid_argument が投げられることを検査する" },
  "処理": [
    "build_lcp に、大きさの違う sa を渡すと投げることを検査する",
    "contains に、大きさの違う sa を渡すと投げることを検査する",
    "build_lcp に、範囲外や重複のある sa を渡すと投げることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_errors() {
    const std::string_view text = "abc";
    expect_throws_invalid([&] { jp_suffix_array::build_lcp(text, {0, 1}); }, "build_lcp は大きさ違いで投げる");
    expect_throws_invalid([&] { jp_suffix_array::contains(text, {0, 1, 2, 3}, "a"); }, "contains は大きさ違いで投げる");
    expect_throws_invalid([&] { jp_suffix_array::build_lcp(text, {0, 1, 3}); }, "build_lcp は範囲外の値で投げる");
    expect_throws_invalid([&] { jp_suffix_array::build_lcp(text, {0, 1, 1}); }, "build_lcp は重複する値で投げる");
}

/*
{
  "責務": { "test_nul_and_high_bytes": "NUL や 0xFF を含むバイト列を、バイト単位で正しく扱うことを検査する" },
  "処理": [
    "NUL と 0xFF を含む文字列の接尾辞配列が、正解と一致するかを検査する",
    "LCP が直接比較の結果と一致するかを検査する"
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
    const std::vector<std::size_t> sa = jp_suffix_array::build_suffix_array(s);
    expect_eq_vec(sa, brute_sa(s), "NUL と 0xFF を含む接尾辞配列");
    expect_eq_vec(jp_suffix_array::build_lcp(s, sa), brute_lcp(s, sa), "NUL と 0xFF を含む LCP");
}

}  // namespace

/*
{
  "責務": { "main": "接尾辞配列ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "固定の例、日本語、乱数との比較、エラー、バイト列の検査を順に実行する",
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
    test_contains_fixed();
    test_japanese();
    test_random_against_brute();
    test_errors();
    test_nul_and_high_bytes();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
