#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_xxhash32.hpp"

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
  "責務": { "test_empty_known_value": "空入力で seed が 0 のとき、公開仕様の既知値 0x02CC5D05 と一致することを確かめる" },
  "処理": [
    "空の入力と seed 0 で xxhash32 を呼ぶ",
    "結果が 0x02CC5D05 と一致することを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["既知の検査値は、仕様から確かめられる空入力の 1 件だけを使う"]
}
*/
void test_empty_known_value() {
    CHECK(jp_xxhash32::xxhash32(std::string_view{}, 0U) == 0x02CC5D05U);
}

/*
{
  "責務": { "test_seed_changes_value": "同じ入力でも seed が違えば値が変わることを確かめる" },
  "処理": [
    "空入力と短い入力と長い入力について、seed 0 と別の seed の値を比べる",
    "すべて値が異なることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_seed_changes_value() {
    const std::string_view long_text = "The quick brown fox jumps over the lazy dog";
    CHECK(jp_xxhash32::xxhash32(std::string_view{}, 0U) != jp_xxhash32::xxhash32(std::string_view{}, 1U));
    CHECK(jp_xxhash32::xxhash32("abc", 0U) != jp_xxhash32::xxhash32("abc", 99U));
    CHECK(jp_xxhash32::xxhash32(long_text, 0U) != jp_xxhash32::xxhash32(long_text, 12345U));
}

/*
{
  "責務": { "test_regression_values": "4 バイト未満、4 バイト以上 16 バイト未満、16 バイト以上の各分岐を通る入力の値を確かめる" },
  "処理": [
    "4 バイト未満の入力（空・1 バイト・3 バイト）の値を検査する",
    "4 バイトちょうどと 16 バイト未満の入力の値を検査する",
    "16 バイトちょうどと 16 バイトを超える入力の値を検査する",
    "長い英文の値を seed 0 と 12345 で検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": [
    "期待値は別に書いた参照実装で計算した回帰用の値であり、外部の検査値とは照合していない（空入力を除く）"
  ]
}
*/
void test_regression_values() {
    // 4 バイト未満の分岐
    CHECK(jp_xxhash32::xxhash32("a", 0U) == 0x550D7456U);
    CHECK(jp_xxhash32::xxhash32("abc", 0U) == 0x32D153FFU);
    CHECK(jp_xxhash32::xxhash32("abc", 99U) == 0xD85C88DEU);
    // 4 バイトの区画の分岐（4 バイトちょうど）
    CHECK(jp_xxhash32::xxhash32("abcd", 0U) == 0xA3643705U);
    // 16 バイトちょうどと 16 バイトを超える、4 レーンの分岐
    CHECK(jp_xxhash32::xxhash32("0123456789abcdef", 0U) == 0xC2C45B69U);
    CHECK(jp_xxhash32::xxhash32("0123456789abcdefg", 0U) == 0xCC79B217U);
    // 長い英文と seed 違い
    const std::string_view long_text = "The quick brown fox jumps over the lazy dog";
    CHECK(jp_xxhash32::xxhash32(long_text, 0U) == 0xE85EA4DEU);
    CHECK(jp_xxhash32::xxhash32(long_text, 12345U) == 0xD1AAD4AAU);
}

/*
{
  "責務": { "test_length_boundaries": "長さ 0 から 40 までの各境界で、先頭の部分が同じでも値が変わることを確かめる" },
  "処理": [
    "長さ n の入力と長さ n + 1 の入力の値を比べる",
    "1 バイトの追加で値が変わることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["4 バイト・16 バイトの境界をまたぐ長さを含む"]
}
*/
void test_length_boundaries() {
    // 文字 'x' を並べた入力を長さごとに作り、1 バイト長いものと比べる
    std::string text;
    for (std::size_t n = 0; n <= 40; ++n) {
        const std::uint32_t current = jp_xxhash32::xxhash32(text, 7U);
        text.push_back(static_cast<char>('a' + static_cast<int>(n % 26)));
        CHECK(current != jp_xxhash32::xxhash32(text, 7U));
    }
}

/*
{
  "責務": { "test_embedded_nul_and_utf8": "NUL を含む入力と UTF-8 の入力を、長さを含めて正しく区別することを確かめる" },
  "処理": [
    "末尾に NUL を足した入力の値が、元の入力と違うことを検査する",
    "UTF-8 の日本語の入力の値を既知の値と比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_embedded_nul_and_utf8() {
    const std::string with_nul("abc\0", 4);
    CHECK(jp_xxhash32::xxhash32(with_nul, 0U) != jp_xxhash32::xxhash32("abc", 0U));
    CHECK(jp_xxhash32::xxhash32("こんにちは、世界", 7U) == 0x234995D5U);
}

/*
{
  "責務": { "test_japanese_alias": "日本語の別名 xxハッシュ32 が xxhash32 と同じ値を返すことを確かめる" },
  "処理": [
    "空入力、短い入力、長い入力について、両方の名前で値を計算する",
    "すべて一致することを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_alias() {
    const std::string_view long_text = "The quick brown fox jumps over the lazy dog";
    CHECK(jp_xxhash32::xxハッシュ32(std::string_view{}, 0U) == jp_xxhash32::xxhash32(std::string_view{}, 0U));
    CHECK(jp_xxhash32::xxハッシュ32("abc", 99U) == jp_xxhash32::xxhash32("abc", 99U));
    CHECK(jp_xxhash32::xxハッシュ32(long_text, 12345U) == jp_xxhash32::xxhash32(long_text, 12345U));
}

}  // namespace

/*
{
  "責務": { "main": "xxhash32 ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "空入力の既知値、seed の影響、回帰用の値、長さの境界、NUL と UTF-8、日本語の別名の検査を順に実行する",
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
    test_empty_known_value();
    test_seed_changes_value();
    test_regression_values();
    test_length_boundaries();
    test_embedded_nul_and_utf8();
    test_japanese_alias();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
