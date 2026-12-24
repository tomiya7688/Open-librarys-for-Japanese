#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_vbyte.hpp"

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
  "責務": { "round_trip_ok": "値の列を符号化してから復号し、元の列と一致するかを返す" },
  "処理": [
    "vbyte_encode で符号化し、vbyte_decode で復号する",
    "復号結果が元の列と同じ長さ・同じ値であるかを確認する"
  ],
  "引数": {
    "values": "往復させる 64 ビットの符号なし整数の列"
  },
  "戻り値": { "same": "往復後の列が元と一致すれば true" },
  "副作用": {},
  "エラー": {},
  "補足": ["往復の検査で共通に使う"]
}
*/
bool round_trip_ok(const std::vector<std::uint64_t>& values) {
    return jp_vbyte::vbyte_decode(jp_vbyte::vbyte_encode(values)) == values;
}

/*
{
  "責務": { "test_round_trip": "0・127・128・2^64-1 などの値が往復で一致することを検査する" },
  "処理": [
    "境界の値を 1 つずつ、および列にまとめて往復させる",
    "各検査の結果を check_result に渡す"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["2^64-1 は 10 バイトで表されることも併せて確認する"]
}
*/
void test_round_trip() {
    CHECK(round_trip_ok({0U}));
    CHECK(round_trip_ok({127U}));
    CHECK(round_trip_ok({128U}));
    CHECK(round_trip_ok({UINT64_MAX}));
    CHECK((round_trip_ok({0U, 127U, 128U, UINT64_MAX})));
    CHECK(round_trip_ok({}));
    CHECK(jp_vbyte::vbyte_encode({UINT64_MAX}).size() == 10U);
    CHECK(jp_vbyte::vbyte_encode({0U}).size() == 1U);
}

/*
{
  "責務": { "test_known_encodings": "既知の符号化結果と一致することを検査する" },
  "処理": [
    "0 は 0x00、127 は 0x7F、128 は {0x80, 0x01} になることを照合する",
    "300 は {0xAC, 0x02} になることを照合する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["下位 7 ビットから先に出す規則を確かめる"]
}
*/
void test_known_encodings() {
    CHECK(jp_vbyte::vbyte_encode({0U}) == std::vector<std::uint8_t>({0x00}));
    CHECK(jp_vbyte::vbyte_encode({127U}) == std::vector<std::uint8_t>({0x7F}));
    CHECK(jp_vbyte::vbyte_encode({128U}) == std::vector<std::uint8_t>({0x80, 0x01}));
    CHECK((jp_vbyte::vbyte_encode({300U}) == std::vector<std::uint8_t>({0xAC, 0x02})));
    CHECK((jp_vbyte::vbyte_encode({1U, 128U}) == std::vector<std::uint8_t>({0x01, 0x80, 0x01})));
}

/*
{
  "責務": { "expect_invalid": "復号が std::invalid_argument を送出することを検査する" },
  "処理": [
    "与えたバイト列を vbyte_decode に渡す",
    "std::invalid_argument が送出されれば成功とする",
    "送出されなければ、または別の例外なら失敗とする"
  ],
  "引数": {
    "bytes": "復号を試すバイトの列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["例外の種類だけを確かめる"]
}
*/
void expect_invalid(const std::vector<std::uint8_t>& bytes, const std::string& label) {
    bool thrown = false;
    try {
        static_cast<void>(jp_vbyte::vbyte_decode(bytes));
    } catch (const std::invalid_argument&) {
        thrown = true;
    } catch (...) {
        thrown = false;
    }
    check_result(thrown, label);
}

/*
{
  "責務": { "test_errors": "切れた入力と過長の入力が std::invalid_argument になることを検査する" },
  "処理": [
    "継続フラグが残ったまま終わる入力を検査する",
    "11 バイト続く過長の入力を検査する",
    "10 バイト目が 64 ビットを超える入力を検査する",
    "正しい 10 バイトの入力は例外にならないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["例外を送出しないことも、正しい入力の検査として含める"]
}
*/
void test_errors() {
    expect_invalid({0x80}, "途中で切れた入力 {0x80}");
    expect_invalid({0x80, 0x80}, "途中で切れた入力 {0x80, 0x80}");
    expect_invalid({0x01, 0x80}, "後半の値が切れた入力 {0x01, 0x80}");
    // 継続フラグが 10 個続く 11 バイトの過長の値
    expect_invalid(std::vector<std::uint8_t>(10U, 0x80U), "継続フラグが 10 個続いて終わる入力");
    expect_invalid(std::vector<std::uint8_t>({0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x01}), "11 バイトの過長の値");
    // 10 バイト目のデータ部が 2 以上は 64 ビットを超える
    expect_invalid(std::vector<std::uint8_t>({0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x02}), "64 ビットを超える値");

    // 正しい入力は例外にならず、2^64-1 に戻る
    bool ok_no_throw = true;
    try {
        ok_no_throw = jp_vbyte::vbyte_decode(std::vector<std::uint8_t>({0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x01})) ==
                      std::vector<std::uint64_t>({UINT64_MAX});
    } catch (...) {
        ok_no_throw = false;
    }
    CHECK(ok_no_throw);
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が英語名と同じ結果を返すことを検査する" },
  "処理": [
    "可変長符号化 と vbyte_encode の結果が一致することを確かめる",
    "可変長復号 と vbyte_decode の結果が一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["UTF-8 の識別子で呼べることを、コンパイルで確かめる"]
}
*/
void test_japanese_aliases() {
    const std::vector<std::uint64_t> values = {0U, 127U, 128U, UINT64_MAX};
    CHECK(jp_vbyte::可変長符号化(values) == jp_vbyte::vbyte_encode(values));
    CHECK(jp_vbyte::可変長復号(jp_vbyte::可変長符号化(values)) == values);
    CHECK(jp_vbyte::可変長復号(jp_vbyte::vbyte_encode(values)) == values);
}

}  // namespace

/*
{
  "責務": { "main": "jp_vbyte ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "往復、既知の符号化結果、例外、日本語の別名の検査を順に実行する",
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
    test_round_trip();
    test_known_encodings();
    test_errors();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
