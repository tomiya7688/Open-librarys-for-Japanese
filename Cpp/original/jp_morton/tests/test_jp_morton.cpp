#include <cstdint>
#include <cstdio>
#include <random>
#include <utility>

#include "jp_morton.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_result": "1 件の検査の結果を数え、失敗したら場所を標準エラーに表示する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、式と場所を表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "file": "検査した場所のファイル名",
    "line": "検査した場所の行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と場所を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ばれる"]
}
*/
void check_result(bool ok, const char* expr, const char* file, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "失敗: %s (%s:%d)\n", expr, file, line);
    }
}

#define CHECK(expr) check_result((expr), #expr, __FILE__, __LINE__)

/*
{
  "責務": { "check_roundtrip": "座標を符号化して復号したとき、元の座標に戻ることを検査する" },
  "処理": [
    "morton_encode2 で符号にする",
    "morton_decode2 で座標に戻す",
    "x と y がそれぞれ一致するか検査する"
  ],
  "引数": {
    "x": "検査する横の座標",
    "y": "検査する縦の座標"
  },
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "check_result を通じて検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["往復一致の検査に使う"]
}
*/
void check_roundtrip(std::uint32_t x, std::uint32_t y) {
    const std::uint64_t code = morton_encode2(x, y);
    const std::pair<std::uint32_t, std::uint32_t> back = morton_decode2(code);
    CHECK(back.first == x);
    CHECK(back.second == y);
}

/*
{
  "責務": { "test_roundtrip": "境界値と固定 seed のランダムな値で往復一致を検査する" },
  "処理": [
    "0・最大値・片方だけ最大の組を検査する",
    "固定 seed の乱数で 10000 組を検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": ["seed は 20261224 で固定し、結果を再現できるようにする"]
}
*/
void test_roundtrip() {
    const std::uint32_t kMax = 0xFFFFFFFFu;
    check_roundtrip(0u, 0u);
    check_roundtrip(kMax, kMax);
    check_roundtrip(kMax, 0u);
    check_roundtrip(0u, kMax);
    check_roundtrip(1u, 0u);
    check_roundtrip(0x80000000u, 0x7FFFFFFFu);

    std::mt19937 rng(20261224u);
    std::uniform_int_distribution<std::uint32_t> dist(0u, kMax);
    for (int i = 0; i < 10000; ++i) {
        const std::uint32_t x = dist(rng);
        const std::uint32_t y = dist(rng);
        check_roundtrip(x, y);
    }
}

/*
{
  "責務": { "test_known_codes": "既知の符号と照合し、ビット配置が正しいことを検査する" },
  "処理": [
    "(1,0)=1、(0,1)=2、(1,1)=3 を検査する",
    "x・y の 1 ビット目を検査する（(2,0)=4、(0,2)=8）",
    "全ビットが 1 のときと交互のビットを検査する",
    "復号で 3 を (1,1) に戻すことを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": ["設計書の既知の符号と一致させる"]
}
*/
void test_known_codes() {
    const std::uint32_t kMax = 0xFFFFFFFFu;
    CHECK(morton_encode2(1u, 0u) == 1u);
    CHECK(morton_encode2(0u, 1u) == 2u);
    CHECK(morton_encode2(1u, 1u) == 3u);
    CHECK(morton_encode2(2u, 0u) == 4u);
    CHECK(morton_encode2(0u, 2u) == 8u);
    CHECK(morton_encode2(0u, 0u) == 0u);
    CHECK(morton_encode2(kMax, 0u) == 0x5555555555555555ULL);
    CHECK(morton_encode2(0u, kMax) == 0xAAAAAAAAAAAAAAAAULL);
    CHECK(morton_encode2(kMax, kMax) == 0xFFFFFFFFFFFFFFFFULL);

    const std::pair<std::uint32_t, std::uint32_t> p = morton_decode2(3u);
    CHECK(p.first == 1u);
    CHECK(p.second == 1u);
    const std::pair<std::uint32_t, std::uint32_t> q = morton_decode2(0xFFFFFFFFFFFFFFFFULL);
    CHECK(q.first == kMax);
    CHECK(q.second == kMax);
}

/*
{
  "責務": { "test_japanese_alias": "日本語の別名が英語名と同じ結果を返すことを検査する" },
  "処理": [
    "モートン符号化2 と morton_encode2 の結果を比べる",
    "モートン復号2 と morton_decode2 の結果を比べる",
    "固定 seed の乱数で数組を比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": ["別名は同名の inline 関数で、UTF-8 の識別子を使う"]
}
*/
void test_japanese_alias() {
    const std::uint32_t kMax = 0xFFFFFFFFu;
    const std::uint32_t samples[] = {0u, 1u, 2u, 3u, 0x12345u, kMax};
    for (std::uint32_t x : samples) {
        for (std::uint32_t y : samples) {
            CHECK(モートン符号化2(x, y) == morton_encode2(x, y));
            const std::uint64_t code = morton_encode2(x, y);
            CHECK(モートン復号2(code) == morton_decode2(code));
        }
    }

    std::mt19937 rng(20261224u);
    std::uniform_int_distribution<std::uint32_t> dist(0u, kMax);
    for (int i = 0; i < 1000; ++i) {
        const std::uint32_t x = dist(rng);
        const std::uint32_t y = dist(rng);
        CHECK(モートン符号化2(x, y) == morton_encode2(x, y));
        const std::uint64_t code = morton_encode2(x, y);
        CHECK(モートン復号2(code) == morton_decode2(code));
        CHECK(モートン復号2(code).first == x);
        CHECK(モートン復号2(code).second == y);
    }
}

}  // namespace

int main() {
    test_roundtrip();
    test_known_codes();
    test_japanese_alias();

    const int passed = g_checks - g_failures;
    std::printf("検査 %d 件、成功 %d 件、失敗 %d 件\n", g_checks, passed, g_failures);
    return g_failures == 0 ? 0 : 1;
}
