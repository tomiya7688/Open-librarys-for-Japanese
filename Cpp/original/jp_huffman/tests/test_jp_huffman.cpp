/*
{
  "責務": { "test_jp_huffman": "jp_huffman の公開関数の規則を自前の検査マクロで確かめる" },
  "処理": [
    "正常系（往復・符号長・空文字・1 種類の文字）を検査する",
    "異常系（不正な UTF-8・符号表にない文字・不正な bit 列）を検査する",
    "検査件数と失敗件数を表示し、失敗があれば非 0 で終了する"
  ],
  "補足": ["外部のテストフレームワークに依存しない"]
}
*/

#include "jp_huffman.hpp"

#include <cstddef>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

// 検査件数と失敗件数を数える
int g_checks = 0;
int g_failures = 0;

/*
{
  "責務": { "record": "1 件の検査結果を数え、失敗なら場所を表示する" },
  "引数": {
    "ok": "検査条件が成り立つなら true",
    "file": "検査箇所のファイル名",
    "line": "検査箇所の行番号",
    "expr": "検査式の文字列"
  },
  "戻り値": {},
  "副作用": { "標準エラー": "失敗時に場所と式を出力する" }
}
*/
void record(bool ok, const char* file, int line, const char* expr) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::cerr << file << ":" << line << ": 失敗: " << expr << "\n";
    }
}

// 検査マクロ。式が偽なら失敗として数える
#define CHECK(expr) record(static_cast<bool>(expr), __FILE__, __LINE__, #expr)

/*
{
  "責務": { "round_trip": "文字列を符号化して復号し、元に戻ることを検査する" },
  "処理": ["build で符号表を作る", "encode して decode する", "結果を元の文字列と比べる"],
  "引数": { "text": "検査する UTF-8 文字列" },
  "戻り値": {}
}
*/
void round_trip(const std::string& text) {
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build(text);
    const std::vector<bool> bits = code.encode(text);
    CHECK(code.decode(bits) == text);
}

/*
{
  "責務": { "throws_invalid": "処理が std::invalid_argument を投げることを検査する" },
  "処理": ["関数を呼び、std::invalid_argument が出たかを数える"],
  "引数": { "fn": "検査する処理" },
  "戻り値": {}
}
*/
template <typename Fn>
void throws_invalid(Fn fn, const char* file, int line, const char* expr) {
    bool thrown = false;
    try {
        fn();
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    record(thrown, file, line, expr);
}

#define CHECK_THROWS_INVALID(expr) throws_invalid([&]() { (void)(expr); }, __FILE__, __LINE__, #expr)

// 日本語（ひらがな・カタカナ・漢字）の往復
void test_japanese_round_trip() {
    round_trip("こんにちは、世界");
    round_trip("吾輩は猫である。名前はまだ無い。");
    round_trip("カタカナのテキストです");
}

// ASCII・4 バイトの絵文字・混在の往復
void test_mixed_round_trip() {
    round_trip("abc ABC 123 !?");
    round_trip("日本語とenglishの混在 😀🎉👍");
    round_trip("結合文字 e\xCC\x81 と異体字");
}

// 空文字は空の符号表と空の bit 列になる
void test_empty() {
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build("");
    CHECK(code.encode("").empty());
    CHECK(code.decode({}) == "");
    CHECK_THROWS_INVALID(code.decode({true}));
    CHECK_THROWS_INVALID(code.encode("a"));
}

// 1 種類の文字だけの入力は 1 ビットの符号になる
void test_single_symbol() {
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build("あああ");
    CHECK(code.encode("あ").size() == 1);
    CHECK(code.encode("あああ").size() == 3);
    CHECK(code.decode(code.encode("ああああ")) == "ああああ");
    // 1 種類の符号表では、符号 0 以外の 1 は対応しない
    CHECK_THROWS_INVALID(code.decode({true}));
}

// 頻度の高い文字ほど符号が短い
void test_frequent_is_shorter() {
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build("aaaaaaaabbbccd");
    CHECK(code.encode("a").size() == 1);
    CHECK(code.encode("a").size() < code.encode("b").size());
    CHECK(code.encode("b").size() <= code.encode("c").size());
    CHECK(code.encode("c").size() >= code.encode("d").size());
}

// 日本語の頻出文字が、珍しい文字より短い符号になる
void test_japanese_frequency() {
    const std::string text = "の の の の の の の の の の 猫 犬 鳥 魚";
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build(text);
    CHECK(code.encode("の").size() < code.encode("猫").size());
    CHECK(code.decode(code.encode(text)) == text);
}

// 同じ入力からは同じ符号表（同じ符号化結果）ができる
void test_deterministic() {
    const std::string text = "同じ入力からは同じ符号が作られる。同じ入力。";
    const std::vector<bool> first = jp_huffman::huffman_code::build(text).encode(text);
    const std::vector<bool> second = jp_huffman::huffman_code::build(text).encode(text);
    CHECK(first == second);
}

// 繰り返しを含む長い文字列でも往復できる（決定的な擬似乱数）
void test_long_round_trip() {
    const std::string alphabet = "あいうえおかきくけこ漢字仮名交じり文😀a1 ";
    // 文字単位で区切るため、UTF-8 の文字の開始位置を集める
    std::vector<std::string> chars;
    for (std::size_t i = 0; i < alphabet.size();) {
        std::size_t len = 1;
        const auto b0 = static_cast<unsigned char>(alphabet[i]);
        if (b0 >= 0xF0) {
            len = 4;
        } else if (b0 >= 0xE0) {
            len = 3;
        } else if (b0 >= 0xC0) {
            len = 2;
        }
        chars.push_back(alphabet.substr(i, len));
        i += len;
    }
    std::uint32_t state = 12345;
    std::string text;
    for (int i = 0; i < 3000; ++i) {
        state = state * 1103515245u + 12345u;
        text += chars[(state >> 16) % chars.size()];
    }
    round_trip(text);
}

// 不正な UTF-8 は build と encode で拒否する
void test_invalid_utf8() {
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xFF"));
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\x80" "abc"));
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xE3\x81"));        // 途中で終わる
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xC0\xAF"));        // 過長表現
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xE0\x80\x80"));    // 過長表現
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xED\xA0\x80"));    // サロゲート
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("\xF4\x90\x80\x80")); // 0x10FFFF 超え
    CHECK_THROWS_INVALID(jp_huffman::huffman_code::build("a\xE3\x81" "x"));  // 継続バイトが不正

    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build("ab");
    CHECK_THROWS_INVALID(code.encode("\xFF"));
}

// 符号表にない文字の符号化は拒否する
void test_unknown_symbol() {
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build("あいう");
    CHECK_THROWS_INVALID(code.encode("か"));
    CHECK_THROWS_INVALID(code.encode("あかい"));
}

// 符号に対応しない bit 列と、途中で終わる bit 列は拒否する
void test_invalid_bits() {
    // 符号 "10" "11" を含む符号表を作る
    const std::string text = "aaabbc";
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build(text);
    const std::vector<bool> bits = code.encode("bc");
    CHECK(code.decode(bits) == "bc");
    // 最後の 1 ビットを落とすと、符号の途中で終わる
    std::vector<bool> truncated = bits;
    truncated.pop_back();
    CHECK_THROWS_INVALID(code.decode(truncated));
}

}  // namespace

int main() {
    test_japanese_round_trip();
    test_mixed_round_trip();
    test_empty();
    test_single_symbol();
    test_frequent_is_shorter();
    test_japanese_frequency();
    test_deterministic();
    test_long_round_trip();
    test_invalid_utf8();
    test_unknown_symbol();
    test_invalid_bits();

    std::cout << "検査件数: " << g_checks << "\n";
    std::cout << "失敗件数: " << g_failures << "\n";
    return g_failures == 0 ? 0 : 1;
}
