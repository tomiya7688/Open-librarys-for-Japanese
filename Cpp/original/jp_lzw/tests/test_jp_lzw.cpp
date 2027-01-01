#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_lzw.hpp"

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
  "例外": {},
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
  "責務": { "roundtrip_ok": "バイト列を符号化してから復号し、元と一致するかを返す" },
  "処理": [
    "lzw_encode で符号列を作る",
    "lzw_decode で文字列へ戻す",
    "元の文字列と一致するかを返す"
  ],
  "引数": {
    "text": "往復させるバイト列"
  },
  "戻り値": { "same": "往復の結果が元と一致すれば true" },
  "副作用": {},
  "例外": {},
  "補足": ["例外が投げられた場合は検査を失敗として扱う（呼び出し側の例外は捕まえない）"]
}
*/
bool roundtrip_ok(const std::string& text) {
    const std::vector<std::uint16_t> codes = jp_lzw::lzw_encode(text);
    return jp_lzw::lzw_decode(codes) == text;
}

/*
{
  "責務": { "max_code": "符号の列の中で最も大きい値を返す" },
  "処理": [
    "先頭から全ての符号を見て、最大値を求める"
  ],
  "引数": {
    "codes": "調べる符号の列"
  },
  "戻り値": { "max": "最大の符号。空なら 0" },
  "副作用": {},
  "例外": {},
  "補足": ["辞書の上限（4095）を超えていないことの検査に使う"]
}
*/
std::uint32_t max_code(const std::vector<std::uint16_t>& codes) {
    std::uint32_t max = 0;
    for (const std::uint16_t c : codes) {
        if (c > max) {
            max = c;
        }
    }
    return max;
}

/*
{
  "責務": { "make_random_bytes": "固定の seed から、指定した種類数のバイト列を作る" },
  "処理": [
    "seed で乱数器を作る",
    "0 から alphabet - 1 までの値を、長さ分だけ順に取り出す"
  ],
  "引数": {
    "seed": "乱数の種",
    "length": "作るバイト列の長さ",
    "alphabet": "使うバイトの種類数（1 から 256）"
  },
  "戻り値": { "bytes": "生成したバイト列" },
  "副作用": {},
  "例外": {},
  "補足": ["同じ引数なら常に同じ列になる（検査の再現性のため）"]
}
*/
std::string make_random_bytes(std::uint32_t seed, std::size_t length, unsigned alphabet) {
    std::mt19937 rng(seed);
    std::uniform_int_distribution<unsigned> dist(0, alphabet - 1);
    std::string bytes;
    bytes.reserve(length);
    for (std::size_t i = 0; i < length; ++i) {
        bytes.push_back(static_cast<char>(dist(rng)));
    }
    return bytes;
}

/*
{
  "責務": { "decode_throws": "復号が std::invalid_argument を投げるかを返す" },
  "処理": [
    "lzw_decode を呼び、例外が投げられれば true を返す",
    "例外が投げられなければ false を返す"
  ],
  "引数": {
    "codes": "復号する符号の列"
  },
  "戻り値": { "thrown": "std::invalid_argument が投げられたら true" },
  "副作用": {},
  "例外": {},
  "補足": ["他の型の例外は捕まえず、そのまま外へ伝える"]
}
*/
bool decode_throws(const std::vector<std::uint16_t>& codes) {
    try {
        (void)jp_lzw::lzw_decode(codes);
    } catch (const std::invalid_argument&) {
        return true;
    }
    return false;
}

/*
{
  "責務": { "test_empty_and_single": "空入力と 1 バイトの入力の符号化と復号を検査する" },
  "処理": [
    "空の文字列は符号が空になり、空の符号列は空の文字列に戻ることを検査する",
    "1 バイトの入力は、その値 1 つの符号になり、元に戻ることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": []
}
*/
void test_empty_and_single() {
    CHECK(jp_lzw::lzw_encode("").empty());
    CHECK(jp_lzw::lzw_decode({}).empty());
    CHECK(roundtrip_ok(""));

    const std::vector<std::uint16_t> one = jp_lzw::lzw_encode("A");
    CHECK(one.size() == 1);
    CHECK(one.size() == 1 && one[0] == 65);
    CHECK(jp_lzw::lzw_decode(one) == "A");
    CHECK(roundtrip_ok("A"));
    CHECK(roundtrip_ok(std::string(1, '\0')));
}

/*
{
  "責務": { "test_known_text": "既知の文字列の往復と、符号の数が元より少ないことを検査する" },
  "処理": [
    "TOBEORNOTTOBEORTOBEORNOT の符号化と復号の往復を検査する",
    "繰り返しのある入力は、符号の数が元の長さより少ないことを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": []
}
*/
void test_known_text() {
    const std::string text = "TOBEORNOTTOBEORTOBEORNOT";
    const std::vector<std::uint16_t> codes = jp_lzw::lzw_encode(text);
    CHECK(roundtrip_ok(text));
    CHECK(codes.size() < text.size());
    CHECK(max_code(codes) < jp_lzw::kMaxDictionarySize);
    CHECK(jp_lzw::lzw_decode(codes) == text);
}

/*
{
  "責務": { "test_kwkwk": "同じ文字が続く入力で、KwKwK の特例を通る往復を検査する" },
  "処理": [
    "1000 個の a の往復を検査する",
    "符号の 2 番目が 256 になり、特例の経路を通ったことを検査する",
    "a と b の交互の列の往復を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": ["a の連続では、2 番目の符号が登録前の値 256 になる"]
}
*/
void test_kwkwk() {
    const std::string run(1000, 'a');
    const std::vector<std::uint16_t> codes = jp_lzw::lzw_encode(run);
    CHECK(codes.size() >= 2);
    CHECK(codes.size() >= 2 && codes[1] == 256);
    CHECK(roundtrip_ok(run));

    std::string alternating;
    for (std::size_t i = 0; i < 500; ++i) {
        alternating += (i % 2 == 0) ? "ab" : "ba";
    }
    CHECK(roundtrip_ok(alternating));

    // 手で作った KwKwK の符号（A の後に 256 は AA になり、AAA に戻る）
    const std::vector<std::uint16_t> manual = {65, 256};
    CHECK(jp_lzw::lzw_decode(manual) == "AAA");
}

/*
{
  "責務": { "test_random_limit": "固定の seed の乱数列で、4096 語の上限を超える往復一致を検査する" },
  "処理": [
    "種類の少ない 4 バイトの乱数列（長さ 100000）を往復させる",
    "種類の多い 256 バイトの乱数列（長さ 50000）を往復させる",
    "どちらも符号が 4095 以下であることを検査し、種類の少ない方は符号 4095 が使われて辞書が上限まで埋まったことを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": ["上限に達した後も、リセットせずに正しく復元できることを確かめる"]
}
*/
void test_random_limit() {
    const std::string few = make_random_bytes(12345, 100000, 4);
    const std::vector<std::uint16_t> few_codes = jp_lzw::lzw_encode(few);
    CHECK(roundtrip_ok(few));
    CHECK(max_code(few_codes) < jp_lzw::kMaxDictionarySize);
    CHECK(max_code(few_codes) == jp_lzw::kMaxDictionarySize - 1);

    const std::string many = make_random_bytes(987, 50000, 256);
    const std::vector<std::uint16_t> many_codes = jp_lzw::lzw_encode(many);
    CHECK(roundtrip_ok(many));
    CHECK(max_code(many_codes) < jp_lzw::kMaxDictionarySize);
    CHECK(many_codes.size() > 1000);
}

/*
{
  "責務": { "test_invalid_codes": "辞書に無い符号が含まれるとき、std::invalid_argument が投げられることを検査する" },
  "処理": [
    "初期辞書に無い先頭の符号（256）で例外が投げられることを検査する",
    "先頭の後に、登録されていない大きすぎる符号（300）が続くと例外になることを検査する",
    "登録されるはずの値とずれた符号（257）で例外になることを検査する",
    "上限を超える値（4096）で例外になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": ["例外は std::invalid_argument の型で投げられることを確かめる"]
}
*/
void test_invalid_codes() {
    CHECK(decode_throws({256}));
    CHECK(decode_throws({65, 300}));
    CHECK(decode_throws({65, 257}));
    CHECK(decode_throws({65, 4096}));
    CHECK(!decode_throws({65, 66, 67}));
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が同名の英語版と同じ結果を返すことを検査する" },
  "処理": [
    "LZW符号化 の結果が lzw_encode と一致することを検査する",
    "LZW復号 の結果が lzw_decode と一致し、往復で元に戻ることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "例外": {},
  "補足": []
}
*/
void test_japanese_aliases() {
    const std::string text = "TOBEORNOTTOBEORTOBEORNOT";
    CHECK(jp_lzw::LZW符号化(text) == jp_lzw::lzw_encode(text));
    CHECK(jp_lzw::LZW復号(jp_lzw::LZW符号化(text)) == text);
    CHECK(jp_lzw::LZW復号(jp_lzw::lzw_encode(text)) == jp_lzw::lzw_decode(jp_lzw::lzw_encode(text)));
    CHECK(jp_lzw::LZW復号({}) == jp_lzw::lzw_decode({}));
}

}  // namespace

/*
{
  "責務": { "main": "jp_lzw ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "空入力、既知の文字列、KwKwK、乱数の上限、不正な符号、日本語の別名の検査を順に実行する",
    "検査数と失敗数を表示し、失敗があれば 1 を返す"
  ],
  "引数": {},
  "戻り値": { "status": "全部成功なら 0、失敗が 1 つでもあれば 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する", "標準エラー": "失敗した検査名を表示する" },
  "例外": {},
  "補足": []
}
*/
int main() {
    test_empty_and_single();
    test_known_text();
    test_kwkwk();
    test_random_limit();
    test_invalid_codes();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
