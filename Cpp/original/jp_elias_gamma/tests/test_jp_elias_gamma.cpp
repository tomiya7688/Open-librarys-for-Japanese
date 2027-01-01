#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_elias_gamma.hpp"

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
  "責務": { "throws_invalid_argument": "関数を呼び、std::invalid_argument が投げられるかを調べる" },
  "処理": [
    "関数を呼ぶ",
    "std::invalid_argument が投げられたら true を返す",
    "例外が無い、または別の例外なら false を返す"
  ],
  "引数": {
    "f": "呼び出す処理（引数を取らない関数オブジェクト）"
  },
  "戻り値": { "thrown": "std::invalid_argument が投げられたら true" },
  "副作用": {},
  "エラー": {},
  "補足": ["別の型の例外は検査失敗として扱う"]
}
*/
template <typename F>
bool throws_invalid_argument(F f) {
    try {
        f();
    } catch (const std::invalid_argument&) {
        return true;
    } catch (...) {
        return false;
    }
    return false;
}

/*
{
  "責務": { "test_known_codes": "既知の符号（1、2、3、4 と、その並び）と照合する" },
  "処理": [
    "1、2、3、4 をそれぞれ符号化し、期待するバイト列と比べる",
    "1、2、3、4 の並びを符号化し、連続したビット列として比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": [
    "1 → 1（0x80）、2 → 010（0x40）、3 → 011（0x60）、4 → 00100（0x20）",
    "並び 1,2,3,4 は 1 010 011 00100 → 0xA6 0x40"
  ]
}
*/
void test_known_codes() {
    CHECK(jp_elias_gamma::gamma_encode({1}) == std::vector<std::uint8_t>({0x80}));
    CHECK(jp_elias_gamma::gamma_encode({2}) == std::vector<std::uint8_t>({0x40}));
    CHECK(jp_elias_gamma::gamma_encode({3}) == std::vector<std::uint8_t>({0x60}));
    CHECK(jp_elias_gamma::gamma_encode({4}) == std::vector<std::uint8_t>({0x20}));
    CHECK(jp_elias_gamma::gamma_encode({1, 2, 3, 4}) == std::vector<std::uint8_t>({0xA6, 0x40}));
    CHECK(jp_elias_gamma::gamma_encode({}).empty());
}

/*
{
  "責務": { "test_round_trip": "固定 seed の擬似乱数と連番で、符号化して復号すると元に戻ることを確かめる" },
  "処理": [
    "1 から 2000 までの連番を符号化し、復号して元の列と比べる",
    "固定 seed の乱数で桁数をばらした値を作り、往復一致を確かめる",
    "UINT64_MAX（64 ビット）も往復できることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["固定 seed なので、毎回同じ値の列で検査する"]
}
*/
void test_round_trip() {
    // 1 から 2000 までの連番
    std::vector<std::uint64_t> sequence;
    for (std::uint64_t v = 1; v <= 2000; ++v) {
        sequence.push_back(v);
    }
    const std::vector<std::uint8_t> encoded = jp_elias_gamma::gamma_encode(sequence);
    CHECK(jp_elias_gamma::gamma_decode(encoded, sequence.size()) == sequence);

    // 固定 seed の擬似乱数で、桁数をばらした値の列を作る
    std::mt19937_64 rng(20261224ULL);
    std::vector<std::uint64_t> random_values;
    for (int i = 0; i < 500; ++i) {
        // 0 から 63 までの右シフト量で桁数をばらす
        const unsigned shift = static_cast<unsigned>(rng() % 64U);
        std::uint64_t v = rng() >> shift;
        if (v == 0) {
            v = 1;
        }
        random_values.push_back(v);
    }
    const std::vector<std::uint8_t> random_encoded = jp_elias_gamma::gamma_encode(random_values);
    CHECK(jp_elias_gamma::gamma_decode(random_encoded, random_values.size()) == random_values);

    // 1 個ずつの往復（末尾の余りのビットを無視できること）
    bool single_ok = true;
    for (std::uint64_t v : random_values) {
        const std::vector<std::uint8_t> one = jp_elias_gamma::gamma_encode({v});
        if (jp_elias_gamma::gamma_decode(one, 1) != std::vector<std::uint64_t>({v})) {
            single_ok = false;
        }
    }
    CHECK(single_ok);

    // 64 ビットの最大値（長さ部は 63 個の 0）
    const std::vector<std::uint64_t> maximum = {UINT64_MAX};
    CHECK(jp_elias_gamma::gamma_decode(jp_elias_gamma::gamma_encode(maximum), 1) == maximum);
}

/*
{
  "責務": { "test_zero_throws": "0 を含む入力が std::invalid_argument になることを確かめる" },
  "処理": [
    "0 だけの列を符号化すると例外になることを確かめる",
    "途中に 0 がある列を符号化すると例外になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_zero_throws() {
    CHECK(throws_invalid_argument([] { jp_elias_gamma::gamma_encode({0}); }));
    CHECK(throws_invalid_argument([] { jp_elias_gamma::gamma_encode({1, 0, 2}); }));
}

/*
{
  "責務": { "test_short_bytes_throws": "bytes が足りないときに std::invalid_argument になることを確かめる" },
  "処理": [
    "空のバイト列から 1 個読もうとすると例外になることを確かめる",
    "1 個目だけ入ったバイト列から 2 個目を読もうとすると例外になることを確かめる",
    "0 だけで終わるバイト列（1 が無い）から読むと例外になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_short_bytes_throws() {
    CHECK(throws_invalid_argument([] { jp_elias_gamma::gamma_decode({}, 1); }));
    CHECK(throws_invalid_argument([] { jp_elias_gamma::gamma_decode({0x80}, 2); }));
    CHECK(throws_invalid_argument([] { jp_elias_gamma::gamma_decode({0x00}, 1); }));
    // 0 個の取り出しは bytes が空でも成功する
    CHECK(jp_elias_gamma::gamma_decode({}, 0).empty());
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が、英語の名前と同じ結果を返すことを確かめる" },
  "処理": [
    "ガンマ符号化の結果が gamma_encode と一致することを確かめる",
    "ガンマ復号の結果が gamma_decode と一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::vector<std::uint64_t> values = {1, 2, 3, 4, 100, 65535, 1000000};
    const std::vector<std::uint8_t> encoded = jp_elias_gamma::gamma_encode(values);
    CHECK(jp_elias_gamma::ガンマ符号化(values) == encoded);
    CHECK(jp_elias_gamma::ガンマ復号(encoded, values.size()) == jp_elias_gamma::gamma_decode(encoded, values.size()));
    CHECK(jp_elias_gamma::ガンマ復号(encoded, values.size()) == values);
    CHECK(throws_invalid_argument([] { jp_elias_gamma::ガンマ符号化({0}); }));
}

}  // namespace

/*
{
  "責務": { "main": "jp_elias_gamma ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "既知の符号、往復一致、例外、日本語の別名の検査を順に実行する",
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
    test_known_codes();
    test_round_trip();
    test_zero_throws();
    test_short_bytes_throws();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
