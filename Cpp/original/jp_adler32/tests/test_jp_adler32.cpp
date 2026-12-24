#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <string>
#include <string_view>

#include "jp_adler32.hpp"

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
  "責務": { "naive_adler32": "法を毎バイト取る素朴な実装で Adler-32 を計算する" },
  "処理": [
    "初期値 a = 1, b = 0 から、各バイトごとに a と b を法で割った余りにする"
  ],
  "引数": {
    "data": "計算するバイト列"
  },
  "戻り値": { "value": "data の Adler-32 の値" },
  "副作用": {},
  "エラー": {},
  "補足": ["区切りの処理を使わず、正解として比べるための素朴な実装"]
}
*/
std::uint32_t naive_adler32(std::string_view data) {
    std::uint32_t a = 1;
    std::uint32_t b = 0;
    for (char c : data) {
        a = (a + static_cast<unsigned char>(c)) % 65521U;
        b = (b + a) % 65521U;
    }
    return (b << 16U) | a;
}

/*
{
  "責務": { "test_empty_and_known": "空入力と既知の値が正しいことを検査する" },
  "処理": [
    "空入力の Adler-32 が 1 になることを確かめる",
    "\"a\"・\"abc\"・\"Wikipedia\" の既知の値と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["既知の値は式から自前で計算して確かめた値"]
}
*/
void test_empty_and_known() {
    CHECK(jp_adler32::adler32(std::string_view()) == 1U);
    CHECK(jp_adler32::adler32("a") == 0x00620062U);
    CHECK(jp_adler32::adler32("abc") == 0x024D0127U);
    CHECK(jp_adler32::adler32("Wikipedia") == 0x11E60398U);
}

/*
{
  "責務": { "test_split_update": "分割して adler32_update で更新した値が、一括計算と一致することを検査する" },
  "処理": [
    "Wikipedia を全ての位置で二つに分け、続けて更新した値を一括計算と比べる",
    "5552 バイトの区切りの前後で分けた長い入力を、三つに分けて比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_split_update() {
    const std::string_view text = "Wikipedia";
    const std::uint32_t whole = jp_adler32::adler32(text);
    bool same = true;
    for (std::size_t cut = 0; cut <= text.size(); ++cut) {
        const std::uint32_t first = jp_adler32::adler32_update(1U, text.substr(0, cut));
        if (jp_adler32::adler32_update(first, text.substr(cut)) != whole) {
            same = false;
        }
    }
    check_result(same, "Wikipedia を任意の位置で二つに分けても一致する");

    // 5552 バイトの区切りの前後で分けた長い入力
    std::string long_text(12000, '\0');
    std::mt19937 engine(20261224U);
    for (char& c : long_text) {
        c = static_cast<char>(engine() & 0xFFU);
    }
    const std::uint32_t long_whole = jp_adler32::adler32(long_text);
    bool long_same = true;
    for (std::size_t cut1 : {1U, 5551U, 5552U, 5553U, 6999U}) {
        const std::string_view sv(long_text);
        std::uint32_t v = jp_adler32::adler32_update(1U, sv.substr(0, cut1));
        v = jp_adler32::adler32_update(v, sv.substr(cut1, 5000U));
        v = jp_adler32::adler32_update(v, sv.substr(cut1 + 5000U));
        if (v != long_whole) {
            long_same = false;
        }
    }
    check_result(long_same, "長い入力を区切りの前後で三つに分けても一致する");
}

/*
{
  "責務": { "test_long_input": "10 万バイトの入力で、法の区切りをまたいでも素朴な実装と一致することを検査する" },
  "処理": [
    "固定の種で擬似乱数のバイト列（10 万バイト）を作る",
    "jp_adler32::adler32 と naive_adler32 の結果を比べる",
    "先頭から数バイトずつ長さを変えた入力も比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["種を固定して、結果を毎回同じにする"]
}
*/
void test_long_input() {
    // 種を固定した生成器（再現性のため）
    std::mt19937 engine(20261224U);
    std::string data(100000, '\0');
    for (char& c : data) {
        c = static_cast<char>(engine() & 0xFFU);
    }
    CHECK(jp_adler32::adler32(data) == naive_adler32(data));

    // 長さを変えた入力（区切りの境界付近を含む）
    bool prefix_same = true;
    for (std::size_t len : {0U, 1U, 255U, 5551U, 5552U, 5553U, 11104U, 33333U}) {
        const std::string_view sv(data.data(), len);
        if (jp_adler32::adler32(sv) != naive_adler32(sv)) {
            prefix_same = false;
        }
    }
    check_result(prefix_same, "長さを変えた入力が素朴な実装と一致する");
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が、本来の関数と同じ結果を返すことを検査する" },
  "処理": [
    "アドラー32 が adler32 と同じ値を返すことを確かめる",
    "アドラー32更新 が adler32_update と同じ値を返すことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::string_view text = "Wikipedia";
    CHECK(jp_adler32::アドラー32(text) == jp_adler32::adler32(text));
    CHECK(jp_adler32::アドラー32(std::string_view()) == 1U);
    CHECK(jp_adler32::アドラー32更新(1U, text) == jp_adler32::adler32_update(1U, text));
    const std::uint32_t first = jp_adler32::アドラー32更新(1U, text.substr(0, 4));
    CHECK(jp_adler32::アドラー32更新(first, text.substr(4)) == jp_adler32::adler32(text));
}

}  // namespace

/*
{
  "責務": { "main": "jp_adler32 ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "既知の値と空入力、分割した更新、長い入力、日本語の別名の検査を順に実行する",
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
    test_empty_and_known();
    test_split_update();
    test_long_input();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
