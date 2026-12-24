#include "jp_lz77.hpp"

#include <cstddef>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

// 検査の件数と失敗の件数を数える
int g_checks = 0;
int g_failures = 0;

/*
{
  "責務": { "CHECK": "条件を1件検査し、件数と失敗件数を更新する" },
  "処理": ["検査件数を1増やす", "条件が偽なら失敗件数を1増やし、場所を標準エラーに出す"],
  "引数": {
    "cond": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": {},
  "副作用": { "g_checks": "検査件数を増やす", "g_failures": "失敗のとき失敗件数を増やす" },
  "エラー": {},
  "補足": ["マクロにして、失敗した行番号を表示できるようにする"]
}
*/
#define CHECK(cond, label)                                                       \
    do {                                                                         \
        ++g_checks;                                                              \
        if (!(cond)) {                                                           \
            ++g_failures;                                                        \
            std::cerr << "失敗: " << (label) << " (" << __FILE__ << ":"          \
                      << __LINE__ << ")\n";                                      \
        }                                                                        \
    } while (false)

/*
{
  "責務": { "roundtrip": "入力を圧縮して復元し、元の文字列と一致するかを検査する" },
  "処理": ["compress で符号語に変換する", "decompress で復元する", "元の文字列と比べる"],
  "引数": {
    "input": "検査する入力のバイト列",
    "window": "compress に渡す窓の大きさ",
    "label": "失敗時に表示する名前"
  },
  "戻り値": { "tokens": "圧縮後の符号語の列（後続の検査に使う）" },
  "副作用": { "g_checks": "検査件数を増やす", "g_failures": "失敗のとき失敗件数を増やす" },
  "エラー": {},
  "補足": ["復元中に例外が出た場合は失敗として数える"]
}
*/
std::vector<lz77::token> roundtrip(const std::string& input, std::size_t window, const std::string& label) {
    std::vector<lz77::token> tokens = lz77::compress(input, window);
    std::string restored;
    bool threw = false;
    try {
        restored = lz77::decompress(tokens);
    } catch (const std::exception&) {
        threw = true;
    }
    CHECK(!threw && restored == input, "往復 " + label);
    return tokens;
}

/*
{
  "責務": { "expect_throw_compress": "compress が std::invalid_argument を投げるかを検査する" },
  "処理": ["window を渡して compress を呼ぶ", "invalid_argument なら成功として数える"],
  "引数": { "window": "compress に渡す窓の大きさ", "label": "失敗時に表示する名前" },
  "戻り値": {},
  "副作用": { "g_checks": "検査件数を増やす", "g_failures": "失敗のとき失敗件数を増やす" },
  "エラー": {},
  "補足": []
}
*/
void expect_throw_compress(std::size_t window, const std::string& label) {
    bool thrown = false;
    try {
        static_cast<void>(lz77::compress("abc", window));
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    CHECK(thrown, label);
}

/*
{
  "責務": { "expect_throw_decompress": "decompress が std::invalid_argument を投げるかを検査する" },
  "処理": ["符号語の列で decompress を呼ぶ", "invalid_argument なら成功として数える"],
  "引数": { "tokens": "復元する符号語の列", "label": "失敗時に表示する名前" },
  "戻り値": {},
  "副作用": { "g_checks": "検査件数を増やす", "g_failures": "失敗のとき失敗件数を増やす" },
  "エラー": {},
  "補足": []
}
*/
void expect_throw_decompress(const std::vector<lz77::token>& tokens, const std::string& label) {
    bool thrown = false;
    try {
        static_cast<void>(lz77::decompress(tokens));
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    CHECK(thrown, label);
}

/*
{
  "責務": { "make_random_bytes": "テスト用の決まった擬似乱数のバイト列を作る" },
  "処理": ["固定の種から線形合同法で値を作る", "下位8ビットを1バイトとして追加する"],
  "引数": { "size": "作るバイト数", "seed": "擬似乱数の種" },
  "戻り値": { "bytes": "作ったバイト列（0 を含む）" },
  "副作用": {},
  "エラー": {},
  "補足": ["同じ種なら毎回同じ列になる（テストを再現可能にするため）"]
}
*/
std::string make_random_bytes(std::size_t size, std::uint32_t seed) {
    std::string bytes;
    std::uint32_t state = seed;
    for (std::size_t i = 0; i < size; ++i) {
        // 線形合同法（定数は一般的な 32 ビット用の値）
        state = state * 1664525U + 1013904223U;
        bytes.push_back(static_cast<char>(state >> 24));
    }
    return bytes;
}

void test_empty_and_single() {
    // 空の入力は空の符号語になり、空に戻る
    CHECK(lz77::compress("").empty(), "空の入力は空の列");
    CHECK(lz77::decompress({}).empty(), "空の列は空の文字列");
    roundtrip("", 4096, "空の入力");

    // 1文字は距離 0・長さ 0 の符号語になる
    const auto one = lz77::compress("a");
    CHECK(one.size() == 1, "1文字は符号語1つ");
    // マクロ引数の中で波括弧のカンマが分かれないよう、期待値を変数に入れる
    const lz77::token expected_one{0, 0, 'a'};
    CHECK(one.size() == 1 && one[0] == expected_one, "1文字の符号語の中身");
    roundtrip("a", 4096, "1文字");
}

void test_repetition() {
    // 同じ文字の繰り返しは少ない符号語に圧縮される
    const std::string run(1000, 'x');
    const auto tokens = roundtrip(run, 4096, "同一文字の連続1000個");
    CHECK(tokens.size() < 10, "同一文字の連続は符号語が少ない");

    // 周期的な文字列（重なる複写を含む）
    std::string periodic;
    for (int i = 0; i < 200; ++i) {
        periodic += "abc";
    }
    const auto periodic_tokens = roundtrip(periodic, 4096, "abc の繰り返し");
    CHECK(periodic_tokens.size() < 10, "周期的な文字列は符号語が少ない");

    // 直前の文字列の繰り返し
    roundtrip("abcabcabcabcabcabcXabcabc", 4096, "途中に別の文字を挟んだ繰り返し");
    roundtrip("aabbaabbaabbaabb", 4096, "2文字ずつの繰り返し");
    roundtrip("abababab", 1, "窓が1の繰り返し");
}

void test_japanese() {
    // UTF-8 の日本語（バイト単位で扱うため、文字境界は気にしない）
    std::string text;
    for (int i = 0; i < 20; ++i) {
        text += "吾輩は猫である。名前はまだ無い。";
    }
    roundtrip(text, 4096, "日本語の繰り返し");
    roundtrip("こんにちは世界、こんにちは日本。", 4096, "日本語の短い文");
    roundtrip("あいうえおかきくけこ", 2, "窓が2の日本語");
}

void test_binary_and_random() {
    // 0 バイトを含む乱数の列（繰り返しを少なくした入力）
    roundtrip(make_random_bytes(2000, 12345U), 4096, "乱数 2000 バイト");
    roundtrip(std::string("\0\0\0\0\xff\0\xff", 7), 4096, "0 とバイト 255 を含む");

    // 乱数の列を小さい窓で圧縮しても復元できる
    roundtrip(make_random_bytes(3000, 777U), 1, "乱数 3000 バイト・窓 1");
    roundtrip(make_random_bytes(3000, 999U), 16, "乱数 3000 バイト・窓 16");

    // 繰り返しと乱数を混ぜた入力
    std::string mixed = make_random_bytes(500, 42U);
    mixed += mixed;
    mixed += make_random_bytes(500, 43U);
    roundtrip(mixed, 4096, "乱数の2回の繰り返しを含む入力");
}

void test_window() {
    // window が 0 のときは invalid_argument
    expect_throw_compress(0, "window=0 は invalid_argument");

    // 既定値（4096）は呼び出せる
    const std::string text = "abcdefgh abcdefgh";
    CHECK(lz77::compress(text) == lz77::compress(text, 4096), "既定の窓は4096");

    // 窓の大きさを超える距離は使われない（末尾の W は次の文字として残す）
    const std::string input = "xyz" + std::string(10, '.') + "xyzW";
    const std::size_t window = 5;
    const auto tokens = lz77::compress(input, window);
    bool within = true;
    for (const auto& t : tokens) {
        if (t.distance > window) {
            within = false;
        }
    }
    CHECK(within, "符号語の距離は窓以下");
    roundtrip(input, window, "窓 5 の往復");

    // 一致が距離 13 の位置にしかない入力で、窓の大きさによって使われるかが変わる
    const std::string far_input = "QRS0123456789QRST";
    const auto far_tokens = lz77::compress(far_input, 100);
    bool found_far = false;
    for (const auto& t : far_tokens) {
        if (t.length == 3 && t.distance == 13) {
            found_far = true;
        }
    }
    CHECK(found_far, "窓内の遠い一致を使う");
    bool found_when_small = false;
    for (const auto& t : lz77::compress(far_input, 12)) {
        if (t.distance == 13) {
            found_when_small = true;
        }
    }
    CHECK(!found_when_small, "窓の外の一致は使わない");
    roundtrip(far_input, 12, "窓 12 の遠い一致");
}

void test_invalid_tokens() {
    // 現在の位置より前を指す距離は不正
    expect_throw_decompress({{1, 1, 'a'}}, "出力が空のとき距離 1 は不正");
    expect_throw_decompress({{0, 2, 'a'}}, "距離 0・長さ 2 は不正");
    expect_throw_decompress({{0, 0, 'a'}, {0, 0, 'b'}, {3, 1, 'c'}}, "出力長 2 のとき距離 3 は不正");
    expect_throw_decompress({{2, 1, 'a'}}, "出力が空のとき距離 2 は不正");

    // 長さ 0 のときは距離も 0 でなければならない
    expect_throw_decompress({{1, 0, 'a'}}, "長さ 0 で距離 1 は不正");

    // 正しい符号語は例外を投げない
    bool ok = true;
    try {
        static_cast<void>(lz77::decompress({{0, 0, 'a'}, {1, 3, 'b'}}));
    } catch (const std::invalid_argument&) {
        ok = false;
    }
    CHECK(ok, "正しい符号語は例外なし");
    // マクロ引数の中で波括弧のカンマが分かれないよう、符号語の列を変数に入れる
    const std::vector<lz77::token> overlap{{0, 0, 'a'}, {1, 3, 'b'}};
    const std::vector<lz77::token> dist_two{{0, 0, 'a'}, {0, 0, 'b'}, {2, 2, 'c'}};
    CHECK(lz77::decompress(overlap) == "aaaab", "重なる複写の展開");
    CHECK(lz77::decompress(dist_two) == "ababc", "距離 2 の複写");
}

void test_token_operators() {
    // 等価判定と非等価判定
    const lz77::token a{1, 2, 'x'};
    const lz77::token b{1, 2, 'x'};
    const lz77::token c{1, 2, 'y'};
    CHECK(a == b, "同じ内容は等しい");
    CHECK(a != c, "次の文字が違えば等しくない");
    CHECK(!(a != b), "同じ内容は非等価ではない");
}

}  // namespace

int main() {
    test_empty_and_single();
    test_repetition();
    test_japanese();
    test_binary_and_random();
    test_window();
    test_invalid_tokens();
    test_token_operators();

    std::cout << "検査件数: " << g_checks << "\n";
    std::cout << "失敗件数: " << g_failures << "\n";
    return g_failures == 0 ? 0 : 1;
}
