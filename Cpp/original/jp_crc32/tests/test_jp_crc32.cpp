#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_crc32.hpp"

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
  "責務": { "test_known_value": "\"123456789\" の CRC-32 が検査値 0xCBF43926 になることを確認する" },
  "処理": [
    "crc32 と日本語の別名で同じ入力の値を求める",
    "両方が 0xCBF43926 であることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["IEEE 802.3 の標準の検査値"]
}
*/
void test_known_value() {
    const std::string_view text = "123456789";
    CHECK(jp_crc32::crc32(text) == 0xCBF43926U);
    CHECK(jp_crc32::巡回冗長検査32(text) == 0xCBF43926U);
}

/*
{
  "責務": { "test_empty": "空の入力の CRC-32 が 0 になることを確認する" },
  "処理": [
    "空の文字列と既定の空の string_view で値を求める",
    "どちらも 0 であることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["初期値と最終 XOR が打ち消し合うため 0 になる"]
}
*/
void test_empty() {
    CHECK(jp_crc32::crc32(std::string_view{}) == 0U);
    CHECK(jp_crc32::crc32("") == 0U);
    CHECK(jp_crc32::巡回冗長検査32("") == 0U);
}

/*
{
  "責務": { "test_split_update": "データを分割して更新した結果が、一括の結果と一致することを確認する" },
  "処理": [
    "全体の値を crc32 で求める",
    "全ての分割位置で、前半の値に後半を加えた結果を比べる",
    "3 つに分けた場合と、1 バイトずつ更新した場合も比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["途中の値は最終 XOR 後の値を渡す"]
}
*/
void test_split_update() {
    const std::string_view text = "The quick brown fox jumps over the lazy dog";
    const std::uint32_t whole = jp_crc32::crc32(text);
    CHECK(whole == 0x414FA339U);

    for (std::size_t cut = 0; cut <= text.size(); ++cut) {
        const std::uint32_t head = jp_crc32::crc32(text.substr(0, cut));
        const std::uint32_t joined = jp_crc32::crc32_update(head, text.substr(cut));
        CHECK(joined == whole);
    }

    // 3 つの区間に分けて順に更新する
    std::uint32_t acc = 0U;
    acc = jp_crc32::crc32_update(acc, text.substr(0, 10));
    acc = jp_crc32::crc32_update(acc, text.substr(10, 20));
    acc = jp_crc32::crc32_update(acc, text.substr(30));
    CHECK(acc == whole);

    // 1 バイトずつ更新する
    std::uint32_t one_by_one = 0U;
    for (const char ch : text) {
        one_by_one = jp_crc32::crc32_update(one_by_one, std::string_view(&ch, 1));
    }
    CHECK(one_by_one == whole);
}

/*
{
  "責務": { "test_japanese_alias": "日本語の別名が、英語の名前と同じ結果を返すことを確認する" },
  "処理": [
    "巡回冗長検査32 と crc32 の結果を、複数の入力で比べる",
    "巡回冗長検査32更新 と crc32_update の結果を比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["別名は同名の inline 関数として提供される"]
}
*/
void test_japanese_alias() {
    const std::string_view inputs[] = {"", "a", "123456789", "日本語のデータ"};
    for (const std::string_view input : inputs) {
        CHECK(jp_crc32::巡回冗長検査32(input) == jp_crc32::crc32(input));
    }

    const std::string_view head = "123456";
    const std::string_view tail = "789";
    const std::uint32_t base = jp_crc32::crc32(head);
    CHECK(jp_crc32::巡回冗長検査32更新(base, tail) == jp_crc32::crc32_update(base, tail));
    CHECK(jp_crc32::巡回冗長検査32更新(base, tail) == 0xCBF43926U);
}

/*
{
  "責務": { "test_high_bytes": "8 ビット目以上の値を含むバイト列でも、符号の影響なく計算されることを確認する" },
  "処理": [
    "0x80 と 0xFF を含むバイト列の値を、分割更新と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["char が符号付きの環境でも同じ結果になることを確認する"]
}
*/
void test_high_bytes() {
    const char raw[] = {static_cast<char>(0x80), static_cast<char>(0xFF), static_cast<char>(0x00), 'A'};
    const std::string_view bytes(raw, sizeof(raw));
    const std::uint32_t whole = jp_crc32::crc32(bytes);
    const std::uint32_t split = jp_crc32::crc32_update(jp_crc32::crc32(bytes.substr(0, 2)), bytes.substr(2));
    CHECK(whole == split);
}

}  // namespace

int main() {
    test_known_value();
    test_empty();
    test_split_update();
    test_japanese_alias();
    test_high_bytes();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
