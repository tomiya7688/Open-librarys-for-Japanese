#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_bitpack.hpp"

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
  "責務": { "throws_as": "関数を呼び、指定した型の例外が投げられたかを返す" },
  "処理": [
    "f を呼ぶ",
    "Ex 型の例外を受けたら true を返す",
    "例外が出なかった場合や別の型の例外の場合は false を返す"
  ],
  "引数": {
    "f": "例外を投げるかを調べる関数オブジェクト"
  },
  "戻り値": { "thrown": "Ex 型の例外が投げられたら true" },
  "副作用": {},
  "エラー": {},
  "補足": ["テンプレート引数 Ex で想定する例外の型を指定する"]
}
*/
template <typename Ex, typename F>
bool throws_as(F f) {
    try {
        f();
    } catch (const Ex&) {
        return true;
    } catch (...) {
        return false;
    }
    return false;
}

/*
{
  "責務": { "make_values": "乱数で、指定したビット幅に収まる値の列を作る" },
  "処理": [
    "乱数生成器から 64 ビットの値を順に取り出す",
    "幅 64 ならそのまま、それ以外は下位 width ビットだけ残す"
  ],
  "引数": {
    "width": "値のビット幅（1 以上 64 以下）",
    "count": "作る値の個数",
    "seed": "乱数の種"
  },
  "戻り値": { "values": "幅に収まる値の列（長さ count）" },
  "副作用": {},
  "エラー": {},
  "補足": ["同じ種なら同じ列になる"]
}
*/
std::vector<std::uint64_t> make_values(std::size_t width, std::size_t count, std::uint64_t seed) {
    std::mt19937_64 engine(seed);
    const std::uint64_t mask = width >= 64 ? ~std::uint64_t{0} : ((std::uint64_t{1} << width) - 1);
    std::vector<std::uint64_t> values(count);
    for (std::size_t i = 0; i < count; ++i) {
        values[i] = engine() & mask;
    }
    return values;
}

/*
{
  "責務": { "test_round_trip": "幅 1・7・8・63・64 で、詰めてから展開すると元に戻ることを検査する" },
  "処理": [
    "各幅について、乱数の値を詰める",
    "詰めた bytes の長さがビット数の切り上げと一致することを確かめる",
    "展開した結果が元の値と一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": {},
  "エラー": {},
  "補足": ["値の個数は幅ごとに変えて、末尾の余りビットの場合も検査する"]
}
*/
void test_round_trip() {
    const std::size_t widths[] = {1, 7, 8, 63, 64};
    std::uint64_t seed = 1;
    for (const std::size_t width : widths) {
        for (const std::size_t count : {std::size_t{0}, std::size_t{1}, std::size_t{13}, std::size_t{100}}) {
            const std::vector<std::uint64_t> values = make_values(width, count, seed++);
            const std::vector<std::uint8_t> bytes = jp_bitpack::bitpack_encode(values, width);
            CHECK(bytes.size() == (count * width + 7) / 8);
            CHECK(jp_bitpack::bitpack_decode(bytes, width, count) == values);
        }
    }
}

/*
{
  "責務": { "test_known_patterns": "既知の詰め方と照合する" },
  "処理": [
    "幅 4 で 1, 2 を詰めると先頭バイトが 0x12 になることを確かめる",
    "余りのビットが 0 になることを確かめる",
    "幅 1 の並びが上位ビットから詰まることを確かめる",
    "幅 64 の値がビッグエンディアンの順に 8 バイトになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": {},
  "エラー": {},
  "補足": ["設計書の詰め方（上位ビットから順に、ビッグエンディアン）と照合する"]
}
*/
void test_known_patterns() {
    // 幅 4 の 1, 2 は 0001 0010 になる
    const std::vector<std::uint8_t> nibbles = jp_bitpack::bitpack_encode({1, 2}, 4);
    CHECK(nibbles.size() == 1);
    CHECK(nibbles.size() == 1 && nibbles[0] == 0x12);

    // 1 個だけなら余りの 4 ビットは 0 になる
    const std::vector<std::uint8_t> single = jp_bitpack::bitpack_encode({1}, 4);
    CHECK(single.size() == 1 && single[0] == 0x10);

    // 幅 1 の 1, 0, 1, 1 は 1011 0000 になる
    const std::vector<std::uint8_t> bits = jp_bitpack::bitpack_encode({1, 0, 1, 1}, 1);
    CHECK(bits.size() == 1 && bits[0] == 0xB0);

    // 幅 64 の 0x0102030405060708 は先頭から順にバイトになる
    const std::vector<std::uint8_t> wide = jp_bitpack::bitpack_encode({0x0102030405060708ULL}, 64);
    const std::vector<std::uint8_t> expected = {0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08};
    CHECK(wide == expected);

    // 幅 8 の 0xAB, 0xCD はそのままバイトになる
    const std::vector<std::uint8_t> bytes8 = jp_bitpack::bitpack_encode({0xAB, 0xCD}, 8);
    CHECK(bytes8.size() == 2 && bytes8[0] == 0xAB && bytes8[1] == 0xCD);
}

/*
{
  "責務": { "test_errors": "範囲外の幅・値、bytes の不足で正しい例外が投げられることを検査する" },
  "処理": [
    "幅 0 と 65 で std::invalid_argument が投げられることを確かめる",
    "値が幅に収まらないとき std::out_of_range が投げられることを確かめる",
    "bytes が足りないとき std::invalid_argument が投げられることを確かめる",
    "幅の範囲外は展開でも std::invalid_argument になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": {},
  "エラー": {},
  "補足": ["例外の型は throws_as で判定する"]
}
*/
void test_errors() {
    const std::vector<std::uint64_t> values = {1, 2};
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_encode(values, 0); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_encode(values, 65); }));
    CHECK(throws_as<std::out_of_range>([&] { jp_bitpack::bitpack_encode({16}, 4); }));
    CHECK(throws_as<std::out_of_range>([&] { jp_bitpack::bitpack_encode({2, 3, 4}, 2); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_decode({0x12}, 4, 3); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_decode({}, 1, 1); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_decode({0x12}, 0, 1); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_decode({0x12}, 65, 1); }));

    // 足りている境界では例外が出ない（幅 4 の 2 個は 1 バイトで足りる）
    CHECK(!throws_as<std::invalid_argument>([&] { jp_bitpack::bitpack_decode({0x12}, 4, 2); }));
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が、英語の名前と同じ結果を返すことを検査する" },
  "処理": [
    "ビット詰めの結果が bitpack_encode の結果と一致することを確かめる",
    "ビット展開の結果が bitpack_decode の結果と一致することを確かめる",
    "別名でも例外が同じ型で投げられることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 の識別子として同名の inline 関数を提供する"]
}
*/
void test_japanese_aliases() {
    const std::vector<std::uint64_t> values = make_values(7, 50, 99);
    const std::vector<std::uint8_t> packed = jp_bitpack::ビット詰め(values, 7);
    CHECK(packed == jp_bitpack::bitpack_encode(values, 7));
    CHECK(jp_bitpack::ビット展開(packed, 7, values.size()) == jp_bitpack::bitpack_decode(packed, 7, values.size()));
    CHECK(jp_bitpack::ビット展開(packed, 7, values.size()) == values);
    CHECK(throws_as<std::out_of_range>([&] { jp_bitpack::ビット詰め({16}, 4); }));
    CHECK(throws_as<std::invalid_argument>([&] { jp_bitpack::ビット展開({0x12}, 4, 3); }));
}

}  // namespace

/*
{
  "責務": { "main": "bitpack ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "往復一致、既知の詰め方、範囲外のエラー、日本語の別名の検査を順に実行する",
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
    test_known_patterns();
    test_errors();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
