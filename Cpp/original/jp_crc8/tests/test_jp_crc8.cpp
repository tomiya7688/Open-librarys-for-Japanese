#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_crc8.hpp"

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

}  // namespace

int main() {
    // 空入力は 0
    CHECK(jp_crc8::crc8(std::string_view("")) == 0x00);
    // 1 バイト 0x00 は CRC も 0
    CHECK(jp_crc8::crc8(std::string_view("\x00", 1)) == 0x00);
    // 1 バイト 0x01 は多項式 x^8 を法とした余り 0x07 になる
    CHECK(jp_crc8::crc8(std::string_view("\x01", 1)) == 0x07);
    // 既知の検査値 "123456789" の CRC-8（多項式 0x07）は 0xF4
    CHECK(jp_crc8::crc8(std::string_view("123456789")) == 0xF4);
    // 日本語の別名は同じ値を返す
    CHECK(jp_crc8::巡回冗長検査8(std::string_view("")) == jp_crc8::crc8(std::string_view("")));
    CHECK(jp_crc8::巡回冗長検査8(std::string_view("123456789")) == 0xF4);
    CHECK(jp_crc8::巡回冗長検査8(std::string_view("\x01", 1)) == jp_crc8::crc8(std::string_view("\x01", 1)));
    // 戻り値の型は std::uint8_t
    CHECK(sizeof(jp_crc8::crc8(std::string_view("a"))) == sizeof(std::uint8_t));

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
