#include "utf8_validate.hpp"

#include <cstdio>
#include <string_view>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

// is_valid_utf8 が noexcept であることを、コンパイル時に確かめる
static_assert(noexcept(utf8_validate::is_valid_utf8(std::string_view{})),
              "is_valid_utf8 は noexcept でなければならない");

/*
{
  "責務": { "expect_true": "bool の値が true であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "値が false なら失敗数を増やし、標準エラーにラベルを表示する"
  ],
  "引数": {
    "actual": "検査する値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_true(bool actual, const char* label) {
    ++g_checks;
    if (!actual) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: false, expected: true)\n", label);
    }
}

/*
{
  "責務": { "expect_size": "std::size_t の値が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
  ],
  "引数": {
    "actual": "実際の値",
    "expected": "期待する値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: %zu, expected: %zu)\n", label, actual, expected);
    }
}

/*
{
  "責務": { "run_tests": "UTF-8 検査の全テストを実行し、失敗の有無を返す" },
  "処理": [
    "空の列・日本語・4 バイト文字が正しいことを検査する",
    "過長表現・サロゲート・U+10FFFF を超える値が不正なことを検査する",
    "途中で切れた列と単独の 0xFF が不正なことを検査する",
    "first_error_offset の位置と npos を検査する"
  ],
  "引数": {},
  "戻り値": { "int": "失敗が無ければ 0、1 件でもあれば 1" },
  "副作用": { "標準出力・標準エラー": "検査結果を表示する" }
}
*/
int run_tests() {
    namespace uv = utf8_validate;

    // 正しい列
    expect_true(uv::is_valid_utf8(""), "正しい: 空の列");
    expect_true(uv::is_valid_utf8("\xE6\x97\xA5\xE6\x9C\xAC"), "正しい: 「日本」");
    expect_true(uv::is_valid_utf8("\xF0\x9F\x98\x80"), "正しい: U+1F600（4 バイト）");
    expect_true(uv::is_valid_utf8("abc"), "正しい: ASCII のみ");
    expect_true(uv::is_valid_utf8("\xC2\x80"), "正しい: U+0080（2 バイトの下限）");
    expect_true(uv::is_valid_utf8("\xDF\xBF"), "正しい: U+07FF（2 バイトの上限）");
    expect_true(uv::is_valid_utf8("\xE0\xA0\x80"), "正しい: U+0800（3 バイトの下限）");
    expect_true(uv::is_valid_utf8("\xED\x9F\xBF"), "正しい: U+D7FF（サロゲートの直前）");
    expect_true(uv::is_valid_utf8("\xEE\x80\x80"), "正しい: U+E000（サロゲートの直後）");
    expect_true(uv::is_valid_utf8("\xF0\x90\x80\x80"), "正しい: U+10000（4 バイトの下限）");
    expect_true(uv::is_valid_utf8("\xF4\x8F\xBF\xBF"), "正しい: U+10FFFF（上限）");

    // 不正な列（過長表現・サロゲート・範囲外）
    expect_true(!uv::is_valid_utf8("\xC0\xAF"), "不正: 過長表現 \\xC0\\xAF");
    expect_true(!uv::is_valid_utf8("\xC1\xBF"), "不正: 過長表現 \\xC1\\xBF");
    expect_true(!uv::is_valid_utf8("\xE0\x80\x80"), "不正: 過長表現 \\xE0\\x80\\x80");
    expect_true(!uv::is_valid_utf8("\xF0\x8F\xBF\xBF"), "不正: 過長表現 \\xF0\\x8F\\xBF\\xBF");
    expect_true(!uv::is_valid_utf8("\xED\xA0\x80"), "不正: サロゲート \\xED\\xA0\\x80");
    expect_true(!uv::is_valid_utf8("\xED\xBF\xBF"), "不正: サロゲート \\xED\\xBF\\xBF");
    expect_true(!uv::is_valid_utf8("\xF4\x90\x80\x80"), "不正: U+10FFFF を超える \\xF4\\x90\\x80\\x80");
    expect_true(!uv::is_valid_utf8("\xF5\x80\x80\x80"), "不正: 先頭 0xF5");

    // 不正な列（途中で切れた列・単独の続きのバイト・単独の 0xFF）
    expect_true(!uv::is_valid_utf8("\xE6\x97"), "不正: 途中で切れた \\xE6\\x97");
    expect_true(!uv::is_valid_utf8("\xF0\x9F\x98"), "不正: 4 バイト文字が途中で切れた");
    expect_true(!uv::is_valid_utf8("\xFF"), "不正: 単独の 0xFF");
    expect_true(!uv::is_valid_utf8("\x80"), "不正: 単独の続きのバイト 0x80");

    // first_error_offset の位置
    expect_size(uv::first_error_offset("a\xFF" "b"), 1, "位置: \"a\\xFFb\" は 1");
    expect_size(uv::first_error_offset("\xE6\x97"), 0, "位置: 途中で切れた列は先頭の 0");
    expect_size(uv::first_error_offset("\xE6\x97\xA5" "a\xC0\xAF"), 4, "位置: 正しい文字の後の不正は 4");
    expect_size(uv::first_error_offset(""), std::string_view::npos, "npos: 空の列");
    expect_size(uv::first_error_offset("\xE6\x97\xA5\xE6\x9C\xAC"), std::string_view::npos,
                "npos: 「日本」は正しい");
    expect_size(uv::first_error_offset("\xF0\x9F\x98\x80"), std::string_view::npos,
                "npos: U+1F600 は正しい");

    if (g_failures != 0) {
        std::fprintf(stderr, "utf8_validate_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("utf8_validate_test: %d 件すべて OK\n", g_checks);
    return 0;
}

}  // namespace

/*
{
  "責務": { "main": "テストを実行し、結果を終了コードで返す" },
  "処理": ["run_tests を呼ぶ"],
  "引数": {},
  "戻り値": { "int": "run_tests の結果（成功 0、失敗 1）" },
  "副作用": { "標準出力・標準エラー": "run_tests の表示を行う" }
}
*/
int main() {
    return run_tests();
}
