#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_reservoir_sample.hpp"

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
    "条件が偽なら失敗数を増やし、標準エラーに検査名を表示する"
  ],
  "引数": {
    "cond": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_true(bool cond, const char *label) {
  ++g_checks;
  if (!cond) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s\n", label);
  }
}

/*
{
  "責務": { "expect_vector_eq": "整数の列が期待どおりかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "要素数と各要素が一致しなければ失敗数を増やし、標準エラーに検査名を表示する"
  ],
  "引数": {
    "actual": "実際の列",
    "expected": "期待する列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void expect_vector_eq(const std::vector<int> &actual,
                      const std::vector<int> &expected, const char *label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: 要素が一致しません\n", label);
  }
}

/*
{
  "責務": { "test_k_zero_throws": "k が 0 のとき std::invalid_argument になることを検査する" },
  "処理": [
    "k が 0 のサンプラーを作る",
    "例外が std::invalid_argument として投げられたかを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_k_zero_throws() {
  bool thrown = false;
  try {
    jp_reservoir_sample::reservoir_sampler<int> s(0, 1);
    (void)s;
  } catch (const std::invalid_argument &) {
    thrown = true;
  }
  expect_true(thrown, "k=0 は std::invalid_argument");
}

/*
{
  "責務": { "test_short_stream_kept_all": "件数が k 以下のとき、全要素がそのまま標本になることを検査する" },
  "処理": [
    "k=5 で 3 件と 5 件を与え、標本が入力と同じ順序で並ぶかを確認する",
    "件数が 0 のとき標本が空であることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_short_stream_kept_all() {
  jp_reservoir_sample::reservoir_sampler<int> a(5, 1);
  expect_true(a.sample().empty(), "件数 0 のとき標本は空");

  jp_reservoir_sample::reservoir_sampler<int> b(5, 1);
  b.offer(10);
  b.offer(20);
  b.offer(30);
  expect_vector_eq(b.sample(), {10, 20, 30}, "件数 3 (k=5) は全件が標本");

  jp_reservoir_sample::reservoir_sampler<int> c(5, 2);
  for (int i = 1; i <= 5; ++i) {
    c.offer(i);
  }
  expect_vector_eq(c.sample(), {1, 2, 3, 4, 5}, "件数 k=5 は全件が標本");
}

/*
{
  "責務": { "test_long_stream_size_and_membership": "長い列で、標本が k 件で、入力の要素だけからなり重複しないことを検査する" },
  "処理": [
    "k=10 で 0 から 999 までを与える",
    "標本の件数が 10 であることを確認する",
    "各要素が入力の範囲内で、重複していないことを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_long_stream_size_and_membership() {
  jp_reservoir_sample::reservoir_sampler<int> s(10, 42);
  for (int i = 0; i < 1000; ++i) {
    s.offer(i);
  }
  const std::vector<int> &sample = s.sample();
  expect_true(sample.size() == 10, "長い列の標本は k 件");

  // 重複の検査に使う、要素ごとの出現フラグ
  std::vector<bool> seen(1000, false);
  bool in_range = true;
  bool unique = true;
  for (int v : sample) {
    if (v < 0 || v >= 1000) {
      in_range = false;
      continue;
    }
    if (seen[static_cast<std::size_t>(v)]) {
      unique = false;
    }
    seen[static_cast<std::size_t>(v)] = true;
  }
  expect_true(in_range, "標本の要素は入力の範囲内");
  expect_true(unique, "標本の要素は重複しない");
}

/*
{
  "責務": { "test_reproducible": "同じ種・同じ入力なら同じ標本になり、種が違えば別の標本になることを検査する" },
  "処理": [
    "同じ種で 2 つのサンプラーに同じ列を与え、標本を比べる",
    "種を変えたサンプラーの標本が、元と違うことを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_reproducible() {
  jp_reservoir_sample::reservoir_sampler<int> a(8, 1234);
  jp_reservoir_sample::reservoir_sampler<int> b(8, 1234);
  jp_reservoir_sample::reservoir_sampler<int> c(8, 9999);
  for (int i = 0; i < 500; ++i) {
    a.offer(i);
    b.offer(i);
    c.offer(i);
  }
  expect_vector_eq(a.sample(), b.sample(), "同じ種なら同じ標本");
  expect_true(a.sample() != c.sample(), "種が違えば標本も違う");
}

/*
{
  "責務": { "test_string_type": "文字列型（日本語を含む）の要素でも標本が作れることを検査する" },
  "処理": [
    "std::string 型のサンプラーに 3 件を与える",
    "標本が入力と同じ内容で並ぶことを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_string_type() {
  jp_reservoir_sample::reservoir_sampler<std::string> s(4, 7);
  s.offer("東京");
  s.offer("大阪");
  s.offer("京都");
  const std::vector<std::string> expected = {"東京", "大阪", "京都"};
  expect_true(s.sample() == expected, "文字列型の標本が入力と一致");
}

/*
{
  "責務": { "test_uniform_trials": "同じ列を多数回抽出し、各要素の抽出の割合がおおよそ一様であることを検査する" },
  "処理": [
    "N=100、k=10 の列を 20000 回、回ごとに違う種で抽出する",
    "各要素が標本に入った回数を数える",
    "期待値 2000 から、標準偏差（約 42）の 5 倍以内にあることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["固定の種を使うので、結果は毎回同じになる"]
}
*/
void test_uniform_trials() {
  // 列の長さ
  const int n = 100;
  // 標本の大きさ
  const std::size_t k = 10;
  // 試行の回数
  const int trials = 20000;
  // 各要素が入った回数
  std::vector<int> counts(n, 0);

  for (int t = 0; t < trials; ++t) {
    jp_reservoir_sample::reservoir_sampler<int> s(
        k, static_cast<std::uint64_t>(t) + 1);
    for (int i = 0; i < n; ++i) {
      s.offer(i);
    }
    for (int v : s.sample()) {
      ++counts[static_cast<std::size_t>(v)];
    }
  }

  // 期待値 = trials * k / n = 2000、標準偏差 = sqrt(trials * p * (1 - p)) = 約 42.4
  const double expected = static_cast<double>(trials) * k / n;
  const double tolerance = 5.0 * 42.5;
  bool all_close = true;
  for (int c : counts) {
    if (static_cast<double>(c) < expected - tolerance ||
        static_cast<double>(c) > expected + tolerance) {
      all_close = false;
    }
  }
  expect_true(all_close, "各要素の抽出回数は期待値の 5 標準偏差以内");
}

/*
{
  "責務": { "test_uniform_long_stream": "大量の列で、標本が位置の先頭から末尾まで偏りなく残ることを検査する" },
  "処理": [
    "N=200000、k=1000 の列を 1 回抽出する",
    "標本の番号を、先頭から 10 区間に分けて数える",
    "各区間の件数が期待値 100 の周辺（± 50）にあることを確認する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["固定の種（7）を使うので、結果は毎回同じになる"]
}
*/
void test_uniform_long_stream() {
  // 列の長さ
  const int n = 200000;
  // 標本の大きさ
  const std::size_t k = 1000;
  jp_reservoir_sample::reservoir_sampler<int> s(k, 7);
  for (int i = 0; i < n; ++i) {
    s.offer(i);
  }
  expect_true(s.sample().size() == k, "大量の列でも標本は k 件");

  // 先頭から 10 区間ごとの件数
  std::vector<int> bins(10, 0);
  for (int v : s.sample()) {
    ++bins[static_cast<std::size_t>(v) / (static_cast<std::size_t>(n) / 10)];
  }
  bool balanced = true;
  for (int b : bins) {
    if (b < 50 || b > 150) {
      balanced = false;
    }
  }
  expect_true(balanced, "区間ごとの件数は期待値 100 の周辺（50〜150）");
}

}  // namespace

/*
{
  "責務": { "main": "全ての検査を実行し、結果を標準出力に表示する" },
  "処理": [
    "各検査を順に実行する",
    "検査数と失敗数を表示する",
    "失敗が 1 つでもあれば終了コード 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "0 なら全検査が成功、1 なら失敗あり" },
  "副作用": { "標準出力": "検査数と失敗数を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  test_k_zero_throws();
  test_short_stream_kept_all();
  test_long_stream_size_and_membership();
  test_reproducible();
  test_string_type();
  test_uniform_trials();
  test_uniform_long_stream();

  std::printf("checks=%d failures=%d\n", g_checks, g_failures);
  std::printf("%s\n", g_failures == 0 ? "PASS" : "FAIL");
  return g_failures == 0 ? 0 : 1;
}
