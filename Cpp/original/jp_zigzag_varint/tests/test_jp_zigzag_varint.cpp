#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_zigzag_varint.hpp"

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
  "責務": { "throws_invalid_argument": "与えた処理が std::invalid_argument を投げるかを調べる" },
  "処理": [
    "関数を実行し、std::invalid_argument を捕まえたら true を返す",
    "例外が出なければ false を返す",
    "別の型の例外は外へ送る"
  ],
  "引数": {
    "f": "実行する処理"
  },
  "戻り値": { "thrown": "std::invalid_argument を投げたなら true" },
  "副作用": {},
  "エラー": {},
  "補足": ["テンプレートの引数は、ラムダ式などの呼び出せるもの"]
}
*/
template <typename F>
bool throws_invalid_argument(F f) {
    try {
        f();
    } catch (const std::invalid_argument&) {
        return true;
    }
    return false;
}

/*
{
  "責務": { "test_known_encodings": "ZigZag と LEB128 の既知の符号化と照合する" },
  "処理": [
    "ZigZag: 0 → 0、-1 → 1、1 → 2、-2 → 3 を検査する",
    "LEB128: 0 → 00、300 → AC 02 を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_known_encodings() {
    CHECK(jp_zigzag_varint::zigzag_encode(0) == 0U);
    CHECK(jp_zigzag_varint::zigzag_encode(-1) == 1U);
    CHECK(jp_zigzag_varint::zigzag_encode(1) == 2U);
    CHECK(jp_zigzag_varint::zigzag_encode(-2) == 3U);

    const std::vector<std::uint8_t> zero = jp_zigzag_varint::varint_encode({0U});
    CHECK(zero == std::vector<std::uint8_t>({0x00U}));
    const std::vector<std::uint8_t> three_hundred = jp_zigzag_varint::varint_encode({300U});
    CHECK(three_hundred == std::vector<std::uint8_t>({0xACU, 0x02U}));
}

/*
{
  "責務": { "test_roundtrip_edges": "符号の範囲の端を含めて往復が一致することを検査する" },
  "処理": [
    "INT64_MIN、INT64_MAX、0、-1 について zigzag の往復を検査する",
    "UINT64_MAX を含む値の列について varint の往復を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_roundtrip_edges() {
    const std::int64_t int_min = std::numeric_limits<std::int64_t>::min();
    const std::int64_t int_max = std::numeric_limits<std::int64_t>::max();
    const std::int64_t edges[] = {int_min, int_max, 0, -1, 1, int_min + 1, int_max - 1};
    for (const std::int64_t v : edges) {
        CHECK(jp_zigzag_varint::zigzag_decode(jp_zigzag_varint::zigzag_encode(v)) == v);
    }
    CHECK(jp_zigzag_varint::zigzag_encode(int_min) == std::numeric_limits<std::uint64_t>::max());
    CHECK(jp_zigzag_varint::zigzag_encode(int_max) == std::numeric_limits<std::uint64_t>::max() - 1U);

    const std::uint64_t umax = std::numeric_limits<std::uint64_t>::max();
    const std::vector<std::uint64_t> values = {0U, 1U, 127U, 128U, 16383U, 16384U, umax - 1U, umax};
    const std::vector<std::uint8_t> bytes = jp_zigzag_varint::varint_encode(values);
    CHECK(jp_zigzag_varint::varint_decode(bytes, values.size()) == values);
    // UINT64_MAX は 10 バイトで表される
    CHECK(jp_zigzag_varint::varint_encode({umax}).size() == 10U);
}

/*
{
  "責務": { "test_seeded_random": "固定 seed の擬似乱数で往復が一致することを検査する" },
  "処理": [
    "固定 seed の乱数生成器で、符号付きの値を 2000 個作る",
    "各値を zigzag で往復し、一致を検査する",
    "同じ乱数の列を varint で連結し、個数を指定して復号して一致を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["seed を固定するため、実行のたびに同じ値を検査する"]
}
*/
void test_seeded_random() {
    std::mt19937_64 engine(20261224U);
    std::vector<std::int64_t> signed_values;
    std::vector<std::uint64_t> unsigned_values;
    for (int i = 0; i < 2000; ++i) {
        const std::uint64_t raw = engine();
        // 桁数をばらすため、乱数の上位ビットで右へずらす量を決める
        const std::uint64_t shifted = raw >> (raw % 64U);
        // 最上位ビットを落として、int64_t の範囲に収まる大きさにする
        const std::int64_t v = static_cast<std::int64_t>(shifted >> 1U);
        signed_values.push_back((raw & 1U) != 0U ? -v : v);
        unsigned_values.push_back(shifted);
    }
    bool zigzag_ok = true;
    for (const std::int64_t v : signed_values) {
        zigzag_ok = zigzag_ok && (jp_zigzag_varint::zigzag_decode(jp_zigzag_varint::zigzag_encode(v)) == v);
    }
    CHECK(zigzag_ok);

    const std::vector<std::uint8_t> bytes = jp_zigzag_varint::varint_encode(unsigned_values);
    CHECK(jp_zigzag_varint::varint_decode(bytes, unsigned_values.size()) == unsigned_values);
}

/*
{
  "責務": { "test_decode_errors": "入力不足と 10 バイト超の例外を検査する" },
  "処理": [
    "空の入力で 1 個要求すると例外になることを検査する",
    "継続ビットが立ったまま終わる入力は例外になることを検査する",
    "11 バイト続く値は例外になることを検査する",
    "10 バイト目の値が 64 ビットに収まらない入力は例外になることを検査する",
    "個数に足りない入力は例外になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_decode_errors() {
    CHECK(throws_invalid_argument([] { jp_zigzag_varint::varint_decode({}, 1U); }));
    CHECK(throws_invalid_argument([] { jp_zigzag_varint::varint_decode({0x80U}, 1U); }));
    // 継続ビットが 10 バイト続く（11 バイト目で終わる値）
    const std::vector<std::uint8_t> eleven(11, 0x80U);
    CHECK(throws_invalid_argument([&eleven] { jp_zigzag_varint::varint_decode(eleven, 1U); }));
    // 10 バイト目の下位 1 ビットを超えた値は 64 ビットに収まらない
    std::vector<std::uint8_t> overflow(9, 0xFFU);
    overflow.push_back(0x02U);
    CHECK(throws_invalid_argument([&overflow] { jp_zigzag_varint::varint_decode(overflow, 1U); }));
    // 2 個要求して 1 個分しか無い
    const std::vector<std::uint8_t> one = {0x01U};
    CHECK(throws_invalid_argument([&one] { jp_zigzag_varint::varint_decode(one, 2U); }));
    // 個数 0 は空の結果
    CHECK(jp_zigzag_varint::varint_decode({}, 0U).empty());
    // 余分なバイトは読まずに count 個で止まる
    const std::vector<std::uint8_t> extra = {0x01U, 0x02U};
    CHECK(jp_zigzag_varint::varint_decode(extra, 1U) == std::vector<std::uint64_t>({1U}));
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が同名の関数と同じ結果になることを検査する" },
  "処理": [
    "ジグザグ符号化と zigzag_encode の結果を比較する",
    "ジグザグ復号と zigzag_decode の結果を比較する",
    "可変長整数符号化と varint_encode の結果を比較する",
    "可変長整数復号と varint_decode の結果を比較する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::int64_t int_min = std::numeric_limits<std::int64_t>::min();
    CHECK(jp_zigzag_varint::ジグザグ符号化(int_min) == jp_zigzag_varint::zigzag_encode(int_min));
    CHECK(jp_zigzag_varint::ジグザグ符号化(-7) == jp_zigzag_varint::zigzag_encode(-7));
    CHECK(jp_zigzag_varint::ジグザグ復号(13U) == jp_zigzag_varint::zigzag_decode(13U));
    CHECK(jp_zigzag_varint::ジグザグ復号(jp_zigzag_varint::zigzag_encode(int_min)) == int_min);

    const std::vector<std::uint64_t> values = {300U, 0U, std::numeric_limits<std::uint64_t>::max()};
    CHECK(jp_zigzag_varint::可変長整数符号化(values) == jp_zigzag_varint::varint_encode(values));
    const std::vector<std::uint8_t> bytes = jp_zigzag_varint::varint_encode(values);
    CHECK(jp_zigzag_varint::可変長整数復号(bytes, values.size()) == jp_zigzag_varint::varint_decode(bytes, values.size()));
    CHECK(throws_invalid_argument([] { jp_zigzag_varint::可変長整数復号({}, 1U); }));
}

}  // namespace

/*
{
  "責務": { "main": "jp_zigzag_varint ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "既知の符号化、端の値の往復、固定 seed の乱数、例外、日本語の別名の検査を順に実行する",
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
    test_known_encodings();
    test_roundtrip_edges();
    test_seeded_random();
    test_decode_errors();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
