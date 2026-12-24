#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_lz78.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_impl": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "line": "検査を書いた行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_impl(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL (line %d): %s\n", line, expr);
    }
}

// 条件を検査する。失敗時は式と行番号を表示する
#define CHECK(cond) check_impl((cond), #cond, __LINE__)

/*
{
  "責務": { "make_random_bytes": "0 から 255 までの任意のバイトからなる乱数の列を作る" },
  "処理": [
    "乱数生成器で長さを 0 から max_len の間に決める",
    "各バイトを 0 から 255 の一様乱数で決める"
  ],
  "引数": {
    "rng": "乱数生成器（呼び出し側が種を決める）",
    "max_len": "作る列の最大の長さ"
  },
  "戻り値": {
    "bytes": "作った乱数のバイト列（NUL と 0xFF を含みうる）"
  },
  "副作用": { "乱数生成器": "状態を進める" },
  "エラー": {},
  "補足": []
}
*/
std::string make_random_bytes(std::mt19937& rng, std::size_t max_len) {
    std::uniform_int_distribution<std::size_t> len_dist(0, max_len);
    std::uniform_int_distribution<int> byte_dist(0, 255);
    const std::size_t len = len_dist(rng);
    std::string bytes;
    bytes.reserve(len);
    for (std::size_t i = 0; i < len; ++i) {
        bytes.push_back(static_cast<char>(byte_dist(rng)));
    }
    return bytes;
}

// 既知の例（abababab）の符号を、仕様どおりに照合する
void test_known_example() {
    // 語句は a, b, ab, aba の順に登録され、末尾の未確定の語句 "b"（番号 2、親 0）は (0,'b') で出力する
    const std::vector<jp_lz78::Code> expected = {{0, 'a'}, {0, 'b'}, {1, 'b'}, {3, 'a'}, {0, 'b'}};
    CHECK(jp_lz78::lz78_encode("abababab") == expected);
    // 復号結果は元の列と完全に一致する
    CHECK(jp_lz78::lz78_decode(expected) == "abababab");
}

// "aa" は (0,'a') の後、未確定の語句 "a"（番号 1、親 0）を (0,'a') で出力する
void test_aa_example() {
    const std::vector<jp_lz78::Code> expected = {{0, 'a'}, {0, 'a'}};
    CHECK(jp_lz78::lz78_encode("aa") == expected);
    CHECK(jp_lz78::lz78_decode(expected) == "aa");
}

// 空文字列の符号化は空の列を返す
void test_empty() {
    CHECK(jp_lz78::lz78_encode("").empty());
    CHECK(jp_lz78::lz78_decode({}).empty());
}

// 末尾が新しい語句で終わる入力は、往復で完全に一致する
void test_exact_roundtrip_on_new_phrase_end() {
    const std::string samples[] = {"a", "ab", "abc", "abab", "\xE3\x81\x82\xE3\x81\x84"};
    for (const std::string& s : samples) {
        CHECK(jp_lz78::lz78_decode(jp_lz78::lz78_encode(s)) == s);
    }
}

// 乱数のバイト列（NUL と 0xFF を含む）で、符号化と復号の往復を確かめる
void test_random_roundtrip() {
    std::mt19937 rng(20261223u);
    for (int iter = 0; iter < 500; ++iter) {
        const std::string text = make_random_bytes(rng, 200);
        const std::string back = jp_lz78::lz78_decode(jp_lz78::lz78_encode(text));
        CHECK(back == text);
    }
}

// 範囲外の辞書番号は std::invalid_argument を投げる
void test_out_of_range_index() {
    bool threw = false;
    try {
        // 最初の符号の時点で使えるのは番号 0 だけなので、1 は範囲外
        jp_lz78::lz78_decode({{1, 'a'}});
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);

    threw = false;
    try {
        // 2 番目の符号の時点で使えるのは 0 から 1 まで、3 は範囲外
        jp_lz78::lz78_decode({{0, 'a'}, {3, 'b'}});
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
}

// 日本語の別名が、英語名と同じ結果を返す
void test_japanese_alias() {
    const std::string text = "\xE3\x81\x82\xE3\x81\x82\xE3\x81\x82";
    CHECK(jp_lz78::符号化(text) == jp_lz78::lz78_encode(text));
    CHECK(jp_lz78::復号(jp_lz78::符号化(text)) == jp_lz78::lz78_decode(jp_lz78::lz78_encode(text)));
}

}  // namespace

int main() {
    test_known_example();
    test_empty();
    test_aa_example();
    test_exact_roundtrip_on_new_phrase_end();
    test_random_roundtrip();
    test_out_of_range_index();
    test_japanese_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
