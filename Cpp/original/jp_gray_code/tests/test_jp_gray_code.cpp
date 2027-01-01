#include <cstdint>
#include <cstdio>
#include <limits>
#include <random>

#include "jp_gray_code.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "CHECK": "条件が真であることを検査し、偽なら失敗として数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、式と場所を標準エラーに表示する"
  ],
  "引数": {
    "cond": "検査する条件式"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["マクロなので、条件式は 1 回だけ評価される"]
}
*/
#define CHECK(cond)                                                            \
  do {                                                                         \
    ++g_checks;                                                                \
    if (!(cond)) {                                                             \
      ++g_failures;                                                            \
      std::fprintf(stderr, "失敗: %s (%s:%d)\n", #cond, __FILE__, __LINE__);   \
    }                                                                          \
  } while (0)

/*
{
  "責務": { "popcount64": "64 ビット値の中で 1 のビットの数を数える" },
  "処理": [
    "値の最下位ビットから順に見て、1 のときだけ数を増やす",
    "値を 1 ビット右へずらし、全ビットを見終えるまで繰り返す"
  ],
  "引数": {
    "value": "1 の数を数える値"
  },
  "戻り値": { "類型": "int", "意味": "1 のビットの数（0 以上 64 以下）" },
  "副作用": {},
  "エラー": {},
  "補足": ["ハミング距離は 2 つの値の XOR の 1 の数で求める"]
}
*/
int popcount64(std::uint64_t value) {
  // 1 のビットの数
  int count = 0;
  while (value != 0) {
    count += static_cast<int>(value & 1U);
    value >>= 1;
  }
  return count;
}

/*
{
  "責務": { "test_round_trip": "代表的な値と固定 seed の乱数で、符号化と復号が往復一致することを検査する" },
  "処理": [
    "0・1・最大値を検査する",
    "固定 seed の乱数を 10000 個作り、それぞれ検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["乱数は seed を固定し、毎回同じ値で検査する"]
}
*/
void test_round_trip() {
  // 代表的な値
  const std::uint64_t fixed[] = {0U, 1U, std::numeric_limits<std::uint64_t>::max()};
  for (std::uint64_t value : fixed) {
    CHECK(jp_gray_code::from_gray(jp_gray_code::to_gray(value)) == value);
    CHECK(jp_gray_code::to_gray(jp_gray_code::from_gray(value)) == value);
  }
  // 固定 seed の乱数
  std::mt19937_64 engine(20261224U);
  for (int i = 0; i < 10000; ++i) {
    const std::uint64_t value = engine();
    CHECK(jp_gray_code::from_gray(jp_gray_code::to_gray(value)) == value);
    CHECK(jp_gray_code::to_gray(jp_gray_code::from_gray(value)) == value);
  }
}

/*
{
  "責務": { "test_adjacent_hamming": "0 から 2^12 - 1 までの隣り合う値の符号が、1 ビットだけ異なることを検査する" },
  "処理": [
    "n を 0 から 2^12 - 2 まで 1 ずつ進める",
    "to_gray(n) と to_gray(n + 1) の XOR の 1 の数を求める",
    "その数が 1 であることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["隣接する値の符号は、反射二進符号の定義上 1 ビットだけ異なる"]
}
*/
void test_adjacent_hamming() {
  // 検査する値の上限（2^12 - 1）
  const std::uint64_t limit = (1ULL << 12) - 1ULL;
  for (std::uint64_t n = 0; n < limit; ++n) {
    const std::uint64_t diff =
        jp_gray_code::to_gray(n) ^ jp_gray_code::to_gray(n + 1);
    CHECK(popcount64(diff) == 1);
  }
}

/*
{
  "責務": { "test_known_values": "to_gray(0..7) の既知の値と、from_gray による逆変換を検査する" },
  "処理": [
    "期待値 0, 1, 3, 2, 6, 7, 5, 4 と to_gray の結果を比べる",
    "from_gray で期待値の元の値に戻ることを検査する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["反射二進符号の標準的な並び"]
}
*/
void test_known_values() {
  // to_gray(0..7) の期待値
  const std::uint64_t expected[] = {0U, 1U, 3U, 2U, 6U, 7U, 5U, 4U};
  for (std::uint64_t n = 0; n < 8; ++n) {
    CHECK(jp_gray_code::to_gray(n) == expected[n]);
    CHECK(jp_gray_code::from_gray(expected[n]) == n);
  }
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が、英語名の関数と同じ結果を返すことを検査する" },
  "処理": [
    "代表的な値と固定 seed の乱数で、グレイ符号化と to_gray の結果を比べる",
    "同じ値で、グレイ復号と from_gray の結果を比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["別名は同名の inline 関数で、中身は英語名の関数を呼ぶだけ"]
}
*/
void test_japanese_aliases() {
  // 代表的な値
  const std::uint64_t fixed[] = {0U, 1U, 7U, 0x8000000000000000ULL,
                                 std::numeric_limits<std::uint64_t>::max()};
  for (std::uint64_t value : fixed) {
    CHECK(jp_gray_code::グレイ符号化(value) == jp_gray_code::to_gray(value));
    CHECK(jp_gray_code::グレイ復号(value) == jp_gray_code::from_gray(value));
  }
  // 固定 seed の乱数
  std::mt19937_64 engine(20261225U);
  for (int i = 0; i < 1000; ++i) {
    const std::uint64_t value = engine();
    CHECK(jp_gray_code::グレイ符号化(value) == jp_gray_code::to_gray(value));
    CHECK(jp_gray_code::グレイ復号(value) == jp_gray_code::from_gray(value));
  }
}

}  // namespace

int main() {
  test_round_trip();
  test_adjacent_hamming();
  test_known_values();
  test_japanese_aliases();

  std::printf("検査件数: %d, 失敗件数: %d\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
