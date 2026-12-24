#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <string_view>

#include "jp_murmur3.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_true(bool ok, const char *label) {
  ++g_checks;
  if (!ok) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s\n", label);
  }
}

/*
{
  "責務": { "expect_eq_u32": "32 ビットの実際の値が期待値と等しいかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "値が違えば失敗数を増やし、両方の値を 16 進で標準エラーに表示する"
  ],
  "引数": {
    "actual": "実際の値",
    "expected": "期待する値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_eq_u32(std::uint32_t actual, std::uint32_t expected, const char *label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s (actual=0x%08x expected=0x%08x)\n", label, actual, expected);
  }
}

/*
{
  "責務": { "test_known_vectors": "公式の値を確かめられる既知のテストベクトルで検査する" },
  "処理": [
    "空入力を seed 0、1、0xffffffff で検査する",
    "ASCII の短い文字列を seed 0 で検査し、末尾の長さ（1 から 3 バイト）と 4 バイト境界を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": [
    "値は Appleby の MurmurHash3（x86_32）の公開された参照実装の出力と一致することを確認したもの"
  ]
}
*/
void test_known_vectors() {
  expect_eq_u32(jp_murmur3::murmur3_32("", 0), 0x00000000u, "empty seed 0");
  expect_eq_u32(jp_murmur3::murmur3_32("", 1), 0x514e28b7u, "empty seed 1");
  expect_eq_u32(jp_murmur3::murmur3_32("", 0xffffffffu), 0x81f16f39u, "empty seed 0xffffffff");
  expect_eq_u32(jp_murmur3::murmur3_32("a", 0), 0x3c2569b2u, "\"a\" seed 0 (tail 1)");
  expect_eq_u32(jp_murmur3::murmur3_32("abc", 0), 0xb3dd93fau, "\"abc\" seed 0 (tail 3)");
  expect_eq_u32(jp_murmur3::murmur3_32("abcd", 0), 0x43ed676au, "\"abcd\" seed 0 (one block)");
  expect_eq_u32(jp_murmur3::murmur3_32("abcde", 0), 0xe89b9af6u, "\"abcde\" seed 0 (block + tail 1)");
  expect_eq_u32(jp_murmur3::murmur3_32("test", 0), 0xba6bd213u, "\"test\" seed 0");
  expect_eq_u32(jp_murmur3::murmur3_32("Hello, world!", 0), 0xc0363e43u, "\"Hello, world!\" seed 0");
  expect_eq_u32(jp_murmur3::murmur3_32("The quick brown fox jumps over the lazy dog", 0), 0x2e4ff723u,
                "fox sentence seed 0");
}

/*
{
  "責務": { "test_seed_and_empty": "空入力と seed の違いで値が変わることを検査する" },
  "処理": [
    "空入力で seed が違えば値が違うことを確かめる",
    "同じ入力で seed が違えば値が違うことを確かめる",
    "同じ入力と seed では同じ値になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_seed_and_empty() {
  expect_true(jp_murmur3::murmur3_32("", 0) != jp_murmur3::murmur3_32("", 1), "empty: seed 0 differs from seed 1");
  expect_true(jp_murmur3::murmur3_32("", 1) != jp_murmur3::murmur3_32("", 2), "empty: seed 1 differs from seed 2");
  expect_true(jp_murmur3::murmur3_32("key", 0) != jp_murmur3::murmur3_32("key", 7),
              "non-empty: seed changes the value");
  expect_true(jp_murmur3::murmur3_32("key", 7) == jp_murmur3::murmur3_32("key", 7),
              "same input and seed give the same value");
}

/*
{
  "責務": { "test_tail_lengths": "末尾が 0 から 3 バイトの各入力で、値が互いに違うことを検査する" },
  "処理": [
    "長さ 0 から 8 の入力を作り、そのハッシュ値を集める",
    "集めた値に同じ値が無いことを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": [ "同じ先頭を持つ長さ違いの入力が、同じ値にならないことの簡単な確認" ]
}
*/
void test_tail_lengths() {
  // 長さ 0 から 8 の入力のハッシュ値
  std::uint32_t values[9] = {};
  // 入力のバイト列（長さ 8 まで）
  const std::string base = "abcdefgh";
  for (std::size_t n = 0; n <= 8; ++n) {
    values[n] = jp_murmur3::murmur3_32(std::string_view(base.data(), n), 0);
  }
  // 値の重複が無いかを確かめる
  bool distinct = true;
  for (std::size_t i = 0; i < 9; ++i) {
    for (std::size_t j = i + 1; j < 9; ++j) {
      if (values[i] == values[j]) {
        distinct = false;
      }
    }
  }
  expect_true(distinct, "prefixes of length 0..8 hash to distinct values");
}

/*
{
  "責務": { "test_alignment_independence": "読み出し位置の整列に依らず、同じ値になることを検査する" },
  "処理": [
    "同じバイト列を、整列された位置と 1 から 3 バイトずらした位置に置く",
    "それぞれのハッシュ値が一致することを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_alignment_independence() {
  // ずらして置くための領域（先頭に余白を持つ）
  unsigned char buffer[64] = {};
  // 置くバイト列
  const char payload[] = "alignment-check-bytes";
  // 置くバイト列の長さ（終端の NUL を除く）
  const std::size_t len = sizeof(payload) - 1;
  // 基準となる値（整列された位置 0 にある入力）
  const std::uint32_t reference = jp_murmur3::murmur3_32(std::string_view(payload, len), 42);

  for (std::size_t offset = 0; offset < 4; ++offset) {
    std::memcpy(buffer + offset, payload, len);
    // ずらした位置にあるバイト列の値
    const std::uint32_t shifted = jp_murmur3::murmur3_32(
        std::string_view(reinterpret_cast<const char *>(buffer + offset), len), 42);
    expect_eq_u32(shifted, reference, "value is independent of alignment");
  }
}

/*
{
  "責務": { "test_utf8_alias": "日本語の別名 MurmurHash3_32 が murmur3_32 と同じ値を返すことを検査する" },
  "処理": [
    "UTF-8 の日本語を含むバイト列と空入力で、別名と本来の関数の値を比べる",
    "seed を変えた場合も一致することを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_utf8_alias() {
  // 日本語を含む UTF-8 のバイト列
  const std::string_view text = "日本語のテキスト";
  expect_eq_u32(jp_murmur3::MurmurHash3_32(text, 0), jp_murmur3::murmur3_32(text, 0), "alias equals murmur3_32");
  expect_eq_u32(jp_murmur3::MurmurHash3_32("", 1), jp_murmur3::murmur3_32("", 1), "alias equals murmur3_32 on empty");
  expect_eq_u32(jp_murmur3::MurmurHash3_32("abcde", 0xdeadbeefu), jp_murmur3::murmur3_32("abcde", 0xdeadbeefu),
                "alias equals murmur3_32 with another seed");
}

/*
{
  "責務": { "test_utf8_known_value": "日本語の文字列の値が同じ入力で再現することを検査する" },
  "処理": [ "同じ UTF-8 の文字列を 2 回ハッシュし、同じ値になることを確かめる" ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査の結果を記録する" },
  "エラー": {},
  "補足": [ "値そのものは固定せず、決定性だけを確かめる" ]
}
*/
void test_utf8_known_value() {
  // 日本語の文字列
  const std::string text = "日本語";
  expect_true(jp_murmur3::murmur3_32(text, 0) == jp_murmur3::murmur3_32(text, 0), "utf-8 input is deterministic");
}

}  // namespace

/*
{
  "責務": { "main": "全ての検査を実行し、検査数と失敗数を表示して終了コードを返す" },
  "処理": [
    "各検査関数を呼ぶ",
    "検査数と失敗数を表示する",
    "失敗が 0 なら 0、そうでなければ 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "失敗が 0 なら 0、1 以上なら 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  test_known_vectors();
  test_seed_and_empty();
  test_tail_lengths();
  test_alignment_independence();
  test_utf8_alias();
  test_utf8_known_value();

  std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
  if (g_failures == 0) {
    std::printf("jp_murmur3 tests: OK\n");
    return 0;
  }
  return 1;
}
