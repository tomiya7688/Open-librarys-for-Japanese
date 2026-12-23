#include "jp_rabin_karp.hpp"

#include <cstddef>
#include <cstdint>
#include <iostream>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace {

int g_checks = 0;
int g_failures = 0;
int g_cases = 0;

// 1 つの検証を記録し、失敗なら場所と式を表示する
#define CHECK(cond)                                                                  \
    do {                                                                             \
        ++g_checks;                                                                  \
        if (!(cond)) {                                                               \
            ++g_failures;                                                            \
            std::cerr << __FILE__ << ":" << __LINE__ << ": CHECK 失敗: " #cond "\n"; \
        }                                                                            \
    } while (0)

/*
{
  "責務": { "brute_find_all": "直接比較だけで全ての一致位置を求める、検証用の基準実装" },
  "処理": [
    "pattern が text より長ければ空を返す",
    "全ての開始位置で部分文字列を直接比較する"
  ],
  "引数": {
    "text": "検索対象の文字列",
    "pattern": "探す文字列（空でないこと）"
  },
  "戻り値": { "positions": "一致した開始位置の昇順の列" },
  "補足": ["ハッシュを使わない。結果の正しさを比べるための基準"]
}
*/
std::vector<std::size_t> brute_find_all(std::string_view text, std::string_view pattern) {
    std::vector<std::size_t> out;
    if (pattern.size() > text.size()) {
        return out;
    }
    for (std::size_t pos = 0; pos + pattern.size() <= text.size(); ++pos) {
        if (text.substr(pos, pattern.size()) == pattern) {
            out.push_back(pos);
        }
    }
    return out;
}

/*
{
  "責務": { "random_text": "検証用のランダムな文字列を作る" },
  "処理": ["指定された文字集合から、指定の長さになるように文字を選ぶ"],
  "引数": {
    "rng": "乱数の生成器（呼び出し側が所有する）",
    "alphabet": "使う文字の集合",
    "length": "作る文字列の長さ"
  },
  "戻り値": { "text": "ランダムに作った文字列" },
  "補足": ["alphabet が空なら空文字列を返す"]
}
*/
std::string random_text(std::mt19937& rng, const std::string& alphabet, std::size_t length) {
    std::string s;
    if (alphabet.empty()) {
        return s;
    }
    std::uniform_int_distribution<std::size_t> pick(0, alphabet.size() - 1);
    s.reserve(length);
    for (std::size_t i = 0; i < length; ++i) {
        s.push_back(alphabet[pick(rng)]);
    }
    return s;
}

/*
{
  "責務": { "test_basic_matches": "基本的な一致位置（重なりを含む）を確かめる" },
  "処理": [
    "離れた一致と重なる一致を検索し、期待する位置と比べる",
    "一致しない場合の空の結果を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": ["空の結果は空の列で、find_first は nullopt になる"]
}
*/
void test_basic_matches() {
    ++g_cases;
    using jp_rabin_karp::find_all;
    using jp_rabin_karp::find_first;

    CHECK((find_all("abcabcabc", "abc") == std::vector<std::size_t>{0, 3, 6}));
    CHECK((find_all("aaaa", "aa") == std::vector<std::size_t>{0, 1, 2}));
    CHECK((find_all("abc", "xyz").empty()));
    CHECK((find_all("ab", "abc").empty()));
    CHECK((find_all("abc", "abc") == std::vector<std::size_t>{0}));
    CHECK((find_all("", "a").empty()));

    CHECK(find_first("xxabxxab", "ab") == std::optional<std::size_t>(2));
    CHECK(find_first("abc", "abc") == std::optional<std::size_t>(0));
    CHECK(!find_first("abc", "xyz").has_value());
    CHECK(!find_first("ab", "abc").has_value());
}

/*
{
  "責務": { "test_utf8_positions": "UTF-8 の文字列で、位置がバイト単位になることを確かめる" },
  "処理": [
    "日本語の文字列で一致を探し、バイト単位の位置と比べる",
    "最初の一致も同じ位置になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": ["日本語の 1 文字は 3 バイトなので、2 番目の一致は 21 になる"]
}
*/
void test_utf8_positions() {
    ++g_cases;
    using jp_rabin_karp::find_all;
    using jp_rabin_karp::find_first;

    // 「こんにちは」は 15 バイト、「世界」は 6 バイト
    const std::string text = "こんにちは世界こんにちは";
    const std::string pattern = "こんにちは";
    CHECK((find_all(text, pattern) == std::vector<std::size_t>{0, 21}));
    CHECK(find_first(text, pattern) == std::optional<std::size_t>(0));
    CHECK(find_first(text, "世界") == std::optional<std::size_t>(15));
    // 「世」は 15、「界」は 18 から始まる
    CHECK((find_all(text, "界") == std::vector<std::size_t>{18}));
    CHECK(find_first("東京都", "京都") == std::optional<std::size_t>(3));
    CHECK(!find_first("東京都", "都京").has_value());
}

/*
{
  "責務": { "test_empty_pattern_throws": "空のパターンは std::invalid_argument になることを確かめる" },
  "処理": [
    "find_all と find_first に空のパターンを渡し、例外が出ることを確かめる",
    "空の text でも空のパターンは例外になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "エラー": { "std::invalid_argument": "空のパターンを検査する" }
}
*/
void test_empty_pattern_throws() {
    ++g_cases;
    bool all_fail = true;
    try {
        (void)jp_rabin_karp::find_all("abc", "");
        all_fail = false;
    } catch (const std::invalid_argument&) {
    }
    CHECK(all_fail);

    all_fail = true;
    try {
        (void)jp_rabin_karp::find_first("", "");
        all_fail = false;
    } catch (const std::invalid_argument&) {
    }
    CHECK(all_fail);
}

/*
{
  "責務": { "test_invalid_modulus_throws": "法が不正な場合に std::invalid_argument になることを確かめる" },
  "処理": [
    "法が 0 の場合に例外になることを確かめる",
    "法が 2^32 以上の場合に例外になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "エラー": { "std::invalid_argument": "modulus が 0 または 2^32 以上" }
}
*/
void test_invalid_modulus_throws() {
    ++g_cases;
    bool zero_throws = false;
    try {
        (void)jp_rabin_karp::detail::rolling_search("abc", "a", 0, 131, false);
    } catch (const std::invalid_argument&) {
        zero_throws = true;
    }
    CHECK(zero_throws);

    bool big_throws = false;
    try {
        (void)jp_rabin_karp::detail::rolling_search("abc", "a", 1ULL << 32, 131, false);
    } catch (const std::invalid_argument&) {
        big_throws = true;
    }
    CHECK(big_throws);
}

/*
{
  "責務": { "test_random_against_brute_force": "既定の法で、ランダムな入力の結果を直接探索と比べる" },
  "処理": [
    "英字と日本語を含む文字集合で、ランダムな text と pattern を作る",
    "find_all の結果を直接探索の結果と比べる",
    "find_first の結果を直接探索の先頭と比べる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": ["乱数は固定の種を使い、毎回同じ入力で検証する"]
}
*/
void test_random_against_brute_force() {
    ++g_cases;
    std::mt19937 rng(20261223U);
    const std::string alphabet = "abc";
    for (int iter = 0; iter < 2000; ++iter) {
        const std::size_t text_len = static_cast<std::size_t>(rng() % 40);
        const std::size_t pat_len = 1 + static_cast<std::size_t>(rng() % 5);
        const std::string text = random_text(rng, alphabet, text_len);
        const std::string pattern = random_text(rng, alphabet, pat_len);
        const auto expected = brute_find_all(text, pattern);
        CHECK(jp_rabin_karp::find_all(text, pattern) == expected);
        if (expected.empty()) {
            CHECK(!jp_rabin_karp::find_first(text, pattern).has_value());
        } else {
            CHECK(jp_rabin_karp::find_first(text, pattern) == std::optional<std::size_t>(expected.front()));
        }
    }
}

/*
{
  "責務": { "test_hash_collisions": "法を小さくして衝突を多発させても、結果が直接探索と一致することを確かめる" },
  "処理": [
    "法を 1 から 11 まで変え、基数も複数の値で試す",
    "衝突が多い状態でランダムな入力を検索し、直接探索と比べる",
    "find_first 相当の検索も直接探索の先頭と比べる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": [
    "法が 1 の時は全ての窓のハッシュが一致するため、直接比較だけで結果が決まる",
    "偽の一致が混ざれば、ここで検出される"
  ]
}
*/
void test_hash_collisions() {
    ++g_cases;
    std::mt19937 rng(7U);
    const std::string alphabet = "abcd";
    const std::uint64_t moduli[] = {1, 2, 3, 5, 7, 11};
    const std::uint64_t bases[] = {0, 1, 2, 256};
    for (std::uint64_t modulus : moduli) {
        for (std::uint64_t base : bases) {
            for (int iter = 0; iter < 300; ++iter) {
                const std::size_t text_len = static_cast<std::size_t>(rng() % 30);
                const std::size_t pat_len = 1 + static_cast<std::size_t>(rng() % 4);
                const std::string text = random_text(rng, alphabet, text_len);
                const std::string pattern = random_text(rng, alphabet, pat_len);
                const auto expected = brute_find_all(text, pattern);
                CHECK(jp_rabin_karp::detail::rolling_search(text, pattern, modulus, base, false) ==
                      expected);
                const auto first = jp_rabin_karp::detail::rolling_search(text, pattern, modulus, base, true);
                if (expected.empty()) {
                    CHECK(first.empty());
                } else {
                    CHECK(first == std::vector<std::size_t>{expected.front()});
                }
            }
        }
    }
}

/*
{
  "責務": { "test_forced_collision_no_false_match": "全てのハッシュが一致する状況で、偽の一致が返らないことを確かめる" },
  "処理": [
    "法を 1 にして全ての窓のハッシュを 0 にする",
    "pattern と同じ長さで違う文字列が並ぶ text を検索する",
    "一致する位置だけが返ることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": ["ハッシュ値は全て一致するので、直接比較が無ければ偽の一致が出る状況になる"]
}
*/
void test_forced_collision_no_false_match() {
    ++g_cases;
    const std::string text = "abababcabab";
    const std::string pattern = "abab";
    const auto expected = brute_find_all(text, pattern);
    CHECK((jp_rabin_karp::detail::rolling_search(text, pattern, 1, 131, false) == expected));
    CHECK((expected == std::vector<std::size_t>{0, 2, 7}));
}

/*
{
  "責務": { "test_long_text": "長い入力で、重なる一致の数と位置が正しいことを確かめる" },
  "処理": [
    "同じ文字だけの長い text と、その一部の pattern を作る",
    "一致の数が text と pattern の長さから求めた値になることを確かめる",
    "末尾の一致位置が正しいことを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "補足": ["長さ 100000 の入力で、窓の更新が末尾まで正しく動くことを見る"]
}
*/
void test_long_text() {
    ++g_cases;
    const std::size_t n = 100000;
    const std::size_t m = 7;
    const std::string text(n, 'a');
    const std::string pattern(m, 'a');
    const auto hits = jp_rabin_karp::find_all(text, pattern);
    CHECK(hits.size() == n - m + 1);
    CHECK(!hits.empty() && hits.back() == n - m);

    const std::string tail_text = std::string(50000, 'x') + "needle";
    CHECK(jp_rabin_karp::find_first(tail_text, "needle") == std::optional<std::size_t>(50000));
}

}  // namespace

int main() {
    test_basic_matches();
    test_utf8_positions();
    test_empty_pattern_throws();
    test_invalid_modulus_throws();
    test_random_against_brute_force();
    test_hash_collisions();
    test_forced_collision_no_false_match();
    test_long_text();

    std::cout << "テストケース " << g_cases << " 件、検証 " << g_checks
              << " 件、失敗 " << g_failures << " 件\n";
    if (g_failures == 0) {
        std::cout << "結果: 成功\n";
        return 0;
    }
    std::cout << "結果: 失敗\n";
    return 1;
}
