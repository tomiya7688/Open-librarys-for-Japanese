#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_fnv1a.hpp"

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
    // 空入力は各オフセット基底を返す
    CHECK(jp_fnv1a::fnv1a_32("") == 0x811c9dc5U);
    CHECK(jp_fnv1a::fnv1a_64("") == 0xcbf29ce484222325ULL);

    // 既知のテストベクトル
    CHECK(jp_fnv1a::fnv1a_32("a") == 0xe40c292cU);
    CHECK(jp_fnv1a::fnv1a_64("a") == 0xaf63dc4c8601ec8cULL);
    CHECK(jp_fnv1a::fnv1a_32("foobar") == 0xbf9cf968U);
    CHECK(jp_fnv1a::fnv1a_64("foobar") == 0x85944171f73967e8ULL);

    // 日本語の別名は同じ値を返す
    CHECK(jp_fnv1a::FNV1a64("") == jp_fnv1a::fnv1a_64(""));
    CHECK(jp_fnv1a::FNV1a32("") == jp_fnv1a::fnv1a_32(""));
    CHECK(jp_fnv1a::FNV1a64("a") == jp_fnv1a::fnv1a_64("a"));
    CHECK(jp_fnv1a::FNV1a32("a") == jp_fnv1a::fnv1a_32("a"));
    CHECK(jp_fnv1a::FNV1a64("foobar") == jp_fnv1a::fnv1a_64("foobar"));
    CHECK(jp_fnv1a::FNV1a32("foobar") == jp_fnv1a::fnv1a_32("foobar"));

    // 同じ入力からは同じ値を返す（決定的）
    CHECK(jp_fnv1a::fnv1a_64("日本語") == jp_fnv1a::fnv1a_64("日本語"));
    CHECK(jp_fnv1a::fnv1a_32("日本語") == jp_fnv1a::fnv1a_32("日本語"));

    // NUL を含むバイト列は、空入力とは別の値になる
    const std::string_view with_nul("\0", 1);
    CHECK(jp_fnv1a::fnv1a_32(with_nul) != jp_fnv1a::fnv1a_32(""));
    CHECK(jp_fnv1a::fnv1a_64(with_nul) != jp_fnv1a::fnv1a_64(""));

    if (g_failures != 0) {
        std::fprintf(stderr, "checks: %d, failures: %d\n", g_checks, g_failures);
        return 1;
    }
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return 0;
}
