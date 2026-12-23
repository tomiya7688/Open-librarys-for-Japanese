#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_count_min_sketch.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_true": "条件が真かを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、標準エラーに検査名を表示する"
  ],
  "引数": {
    "condition": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["失敗しても止まらず、最後に全体の結果を表示する"]
}
*/
void expect_true(bool condition, const char* label) {
  ++g_checks;
  if (!condition) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s\n", label);
  }
}

/*
{
  "責務": { "expect_eq": "2 つの値が等しいかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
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
  },
  "エラー": {},
  "補足": ["値は符号なし 64 ビットとして表示する"]
}
*/
void expect_eq(std::uint64_t actual, std::uint64_t expected, const char* label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s (actual=%llu expected=%llu)\n", label,
                 static_cast<unsigned long long>(actual),
                 static_cast<unsigned long long>(expected));
  }
}

/*
{
  "責務": { "next_random": "固定シードの決定的な乱数を 1 つ進める（splitmix64）" },
  "処理": [
    "状態に定数を足す",
    "ビットを混ぜて、結果を状態と一緒に返す"
  ],
  "引数": {
    "state": "乱数の状態（呼び出しごとに更新される）"
  },
  "戻り値": { "value": "64 ビットの乱数" },
  "副作用": { "state": "乱数の状態を進める" },
  "エラー": {},
  "補足": ["テストを毎回同じ結果にするため、標準の乱数エンジンは使わない"]
}
*/
std::uint64_t next_random(std::uint64_t& state) {
  state += 0x9E3779B97F4A7C15ULL;
  std::uint64_t z = state;
  z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
  z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
  return z ^ (z >> 31);
}

/*
{
  "責務": { "make_key": "番号から、日本語を含む固定の文字列を作る" },
  "処理": [
    "日本語の接頭辞に番号を連結する"
  ],
  "引数": {
    "index": "キーの番号"
  },
  "戻り値": { "key": "作成した文字列" },
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 のバイト列のまま連結する"]
}
*/
std::string make_key(std::size_t index) {
  return std::string("東京都-") + std::to_string(index);
}

/*
{
  "責務": { "test_constructor_rejects_zero": "幅または深さが 0 のとき invalid_argument になることを検査する" },
  "処理": [
    "幅 0 で作り、invalid_argument が出ることを確かめる",
    "深さ 0 で作り、invalid_argument が出ることを確かめる",
    "両方 1 以上なら例外が出ないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_constructor_rejects_zero() {
  bool threw_width = false;
  try {
    jp_count_min_sketch::count_min_sketch sketch(0, 4);
  } catch (const std::invalid_argument&) {
    threw_width = true;
  }
  expect_true(threw_width, "width=0 は invalid_argument");

  bool threw_depth = false;
  try {
    jp_count_min_sketch::count_min_sketch sketch(4, 0);
  } catch (const std::invalid_argument&) {
    threw_depth = true;
  }
  expect_true(threw_depth, "depth=0 は invalid_argument");

  bool threw_ok = false;
  try {
    jp_count_min_sketch::count_min_sketch sketch(1, 1);
  } catch (...) {
    threw_ok = true;
  }
  expect_true(!threw_ok, "width=1, depth=1 は例外にならない");
}

/*
{
  "責務": { "test_constructor_rejects_overflow": "width * depth が溢れるとき length_error になることを検査する" },
  "処理": [
    "大きすぎる幅と深さの積で作り、length_error が出ることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["確保は行われず、積の検査で止まることを確かめる"]
}
*/
void test_constructor_rejects_overflow() {
  const std::size_t big = std::numeric_limits<std::size_t>::max() / 2 + 1;
  bool threw = false;
  try {
    jp_count_min_sketch::count_min_sketch sketch(big, 2);
  } catch (const std::length_error&) {
    threw = true;
  }
  expect_true(threw, "width * depth が溢れると length_error");
}

/*
{
  "責務": { "test_empty_and_exact": "空の表は 0 を返し、衝突が無ければ件数どおりになることを検査する" },
  "処理": [
    "空の表で未登録の文字列の推定が 0 になることを確かめる",
    "少数の文字列を大きな表に入れ、推定が件数と一致することを確かめる",
    "同じ文字列を複数回入れると件数が合計されることを確かめる",
    "件数 0 の add は表を変えないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["幅 65536 では、3 件程度の衝突はほぼ起きない"]
}
*/
void test_empty_and_exact() {
  jp_count_min_sketch::count_min_sketch empty(64, 3);
  expect_eq(empty.estimate("東京"), 0, "空の表の推定は 0");

  jp_count_min_sketch::count_min_sketch sketch(65536, 4);
  sketch.add("東京", 3);
  sketch.add("大阪", 1);
  sketch.add("東京", 2);
  sketch.add("京都", 0);
  expect_eq(sketch.estimate("東京"), 5, "同じ文字列の件数は合計される");
  expect_eq(sketch.estimate("大阪"), 1, "1 件の文字列は 1");
  expect_eq(sketch.estimate("京都"), 0, "件数 0 の add は表を変えない");
  expect_eq(sketch.width(), 65536, "width() は指定値を返す");
  expect_eq(sketch.depth(), 4, "depth() は指定値を返す");
}

/*
{
  "責務": { "test_saturation": "計数値が UINT64_MAX で飽和し、溢れて小さくならないことを検査する" },
  "処理": [
    "UINT64_MAX を 1 回入れる",
    "さらに 5 を入れても推定が UINT64_MAX のままであることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["飽和しないと、加算の溢れで推定が真の値より小さくなる"]
}
*/
void test_saturation() {
  jp_count_min_sketch::count_min_sketch sketch(128, 2);
  const std::uint64_t max64 = std::numeric_limits<std::uint64_t>::max();
  sketch.add("飽和", max64);
  sketch.add("飽和", 5);
  expect_eq(sketch.estimate("飽和"), max64, "飽和後も推定は UINT64_MAX");
}

/*
{
  "責務": { "test_overestimate_and_error_bound": "多数の文字列で、推定が真の値以上であり誤差が目安の範囲に入ることを検査する" },
  "処理": [
    "固定シードで、幅 2048・深さ 5 の表に 5000 種類の文字列を件数を変えて入れる",
    "全キーについて、推定が真の値以上であることを確かめる",
    "誤差が (e / 幅) * 総件数 を超えるキーの割合が 2% 以下であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": [
    "深さ 5 では、超える確率の目安は e^-5（約 0.7%）",
    "乱数は固定シードなので、結果は毎回同じになる"
  ]
}
*/
void test_overestimate_and_error_bound() {
  // 表の幅
  const std::size_t width = 2048;
  // 表の深さ
  const std::size_t depth = 5;
  // 種類の数
  const std::size_t keys = 5000;
  jp_count_min_sketch::count_min_sketch sketch(width, depth);
  // 真の件数（キーの番号ごと）
  std::vector<std::uint64_t> truth(keys, 0);
  // 乱数の状態（固定シード）
  std::uint64_t state = 20261223ULL;
  // 総件数
  std::uint64_t total = 0;
  for (std::size_t i = 0; i < keys; ++i) {
    // このキーの件数（1 から 20）
    const std::uint64_t count = 1 + next_random(state) % 20;
    truth[i] = count;
    total += count;
    sketch.add(make_key(i), count);
  }

  // 真の値未満になったキーの数
  std::size_t under = 0;
  // 誤差が目安を超えたキーの数
  std::size_t over_bound = 0;
  // 誤差の目安（e / 幅 * 総件数）
  const double bound = std::exp(1.0) / static_cast<double>(width) * static_cast<double>(total);
  for (std::size_t i = 0; i < keys; ++i) {
    // 推定値
    const std::uint64_t estimate = sketch.estimate(make_key(i));
    if (estimate < truth[i]) {
      ++under;
    }
    // 推定と真の値の差
    const double error = static_cast<double>(estimate - truth[i]);
    if (error > bound) {
      ++over_bound;
    }
  }
  expect_eq(under, 0, "推定は真の値以上");
  expect_true(static_cast<double>(over_bound) <= 0.02 * static_cast<double>(keys),
              "誤差が目安を超えるキーは 2% 以下");
  std::printf("error-bound: total=%llu bound=%.1f over=%zu/%zu\n",
              static_cast<unsigned long long>(total), bound, over_bound, keys);
}

/*
{
  "責務": { "test_unseen_key_is_not_negative": "未登録の文字列が、他の文字列の件数に関係なく真の値 0 以上になることを検査する" },
  "処理": [
    "多数の文字列を入れてから、入れていない文字列を推定する",
    "推定が 0 以上（符号なしなので常に成立）で、表が壊れていないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["未登録の推定は衝突による過大な値になりうるが、表の範囲内で求まることを確かめる"]
}
*/
void test_unseen_key_is_not_negative() {
  jp_count_min_sketch::count_min_sketch sketch(256, 3);
  for (std::size_t i = 0; i < 1000; ++i) {
    sketch.add(make_key(i), 1);
  }
  // 未登録の推定。衝突があれば 0 より大きくてよい
  const std::uint64_t estimate = sketch.estimate("未登録-キー");
  expect_true(estimate <= 1000, "未登録の推定は総件数以下");
}

}  // namespace

/*
{
  "責務": { "main": "全テストを実行し、失敗数を終了コードにして返す" },
  "処理": [
    "各検査を順に実行する",
    "検査数と失敗数を標準出力に表示する",
    "失敗が 0 なら 0、そうでなければ 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "0 は全検査成功、1 は失敗あり" },
  "副作用": { "標準出力": "検査の件数と結果を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  test_constructor_rejects_zero();
  test_constructor_rejects_overflow();
  test_empty_and_exact();
  test_saturation();
  test_overestimate_and_error_bound();
  test_unseen_key_is_not_negative();

  std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
