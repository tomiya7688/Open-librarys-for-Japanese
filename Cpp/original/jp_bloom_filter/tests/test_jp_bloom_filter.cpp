#include <cmath>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>

#include "jp_bloom_filter.hpp"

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
  "責務": { "expect_near": "実際の値が期待値の許容範囲に入るかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "実際の値と期待値の差が許容誤差を超えたら、失敗数を増やして両方の値を表示する"
  ],
  "引数": {
    "actual": "実際の値",
    "expected": "期待する値",
    "tolerance": "許容する差の大きさ（絶対値）",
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
void expect_near(double actual, double expected, double tolerance,
                 const char *label) {
  ++g_checks;
  if (!(std::fabs(actual - expected) <= tolerance)) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: actual=%.6f expected=%.6f\n", label,
                 actual, expected);
  }
}

/*
{
  "責務": { "expect_invalid_argument": "関数が std::invalid_argument を投げることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "関数を呼び、std::invalid_argument が投げられれば成功とする",
    "投げられなかった、または別の例外なら失敗数を増やす"
  ],
  "引数": {
    "f": "検査する処理（引数なしで呼び出せる関数オブジェクト）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": [ "std::invalid_argument 以外の例外は、検査を失敗として扱う" ]
}
*/
template <typename F>
void expect_invalid_argument(F f, const char *label) {
  ++g_checks;
  try {
    f();
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: 例外が投げられなかった\n", label);
  } catch (const std::invalid_argument &) {
    // 期待どおりの例外
  } catch (...) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: 想定外の例外が投げられた\n", label);
  }
}

/*
{
  "責務": { "random_key": "英小文字の乱数の文字列を、接頭辞つきで作る" },
  "処理": [
    "接頭辞を先頭に入れる",
    "英小文字を len 文字、乱数で選んで後ろに付ける"
  ],
  "引数": {
    "rng": "乱数の生成器（呼ばれるたびに状態が進む）",
    "prefix": "先頭に付ける接頭辞",
    "len": "乱数部分の文字数"
  },
  "戻り値": {
    "key": "接頭辞と乱数部分を連結した文字列"
  },
  "副作用": {
    "rng": "乱数の状態を進める"
  },
  "エラー": {},
  "補足": [ "接頭辞を変えると、別の集合の文字列として扱える" ]
}
*/
std::string random_key(std::mt19937 &rng, const char *prefix, std::size_t len) {
  // 生成する文字列
  std::string key(prefix);
  std::uniform_int_distribution<int> letter(0, 25);
  for (std::size_t i = 0; i < len; ++i) {
    key.push_back(static_cast<char>('a' + letter(rng)));
  }
  return key;
}

/*
{
  "責務": { "measure_false_positive_rate": "入れていない文字列を調べ、偽陽性の割合を実測する" },
  "処理": [
    "乱数で入れる文字列（in- 接頭辞）を n 件作り、フィルタへ追加する",
    "乱数で入れない文字列（out- 接頭辞）を probes 件作る",
    "入れていない文字列のうち true になった件数の割合を返す"
  ],
  "引数": {
    "filter": "検査するフィルタ（空の状態で渡す）",
    "n": "入れる文字列の件数",
    "probes": "調べる入っていない文字列の件数",
    "seed": "乱数の種"
  },
  "戻り値": {
    "rate": "実測した偽陽性率"
  },
  "副作用": {
    "filter": "n 件の文字列を追加する"
  },
  "エラー": {},
  "補足": [ "接頭辞を分けているので、調べる文字列は入れた文字列と重ならない" ]
}
*/
double measure_false_positive_rate(jp_bloom_filter::bloom_filter &filter,
                                   std::size_t n, std::size_t probes,
                                   unsigned seed) {
  std::mt19937 rng(seed);
  for (std::size_t i = 0; i < n; ++i) {
    filter.insert(random_key(rng, "in-", 12));
  }
  // 偽陽性になった件数
  std::size_t hits = 0;
  for (std::size_t i = 0; i < probes; ++i) {
    if (filter.possibly_contains(random_key(rng, "out-", 12))) {
      ++hits;
    }
  }
  return static_cast<double>(hits) / static_cast<double>(probes);
}

/*
{
  "責務": { "test_invalid_arguments": "ビット数と個数が 0 のときに例外が投げられることを検査する" },
  "処理": [
    "ビット数が 0 のフィルタを作り、std::invalid_argument を確かめる",
    "個数が 0 のフィルタを作り、std::invalid_argument を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void test_invalid_arguments() {
  expect_invalid_argument([] { jp_bloom_filter::bloom_filter f(0, 3); },
                          "bit_count が 0 は例外");
  expect_invalid_argument([] { jp_bloom_filter::bloom_filter f(8, 0); },
                          "hash_count が 0 は例外");
  expect_invalid_argument([] { jp_bloom_filter::bloom_filter f(0, 0); },
                          "両方 0 は例外");
}

/*
{
  "責務": { "test_no_false_negatives": "追加した文字列が、必ず true になることを検査する（偽陰性がないこと）" },
  "処理": [
    "m = 4096、k = 4 のフィルタに 500 件の文字列を追加する",
    "追加した文字列をすべて調べ、true になることを確かめる",
    "空のフィルタでは、どの文字列も false になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void test_no_false_negatives() {
  jp_bloom_filter::bloom_filter filter(4096, 4);
  // 空のフィルタは、どの文字列にも false を返す
  expect_true(!filter.possibly_contains("item-0"), "空のフィルタは false");
  for (int i = 0; i < 500; ++i) {
    filter.insert("item-" + std::to_string(i));
  }
  // 追加した 500 件がすべて true になるか
  bool all_found = true;
  for (int i = 0; i < 500; ++i) {
    all_found = all_found && filter.possibly_contains("item-" + std::to_string(i));
  }
  expect_true(all_found, "追加した 500 件はすべて true");
}

/*
{
  "責務": { "test_utf8_and_edge_strings": "日本語の UTF-8 と空文字列を正しく扱えることを検査する" },
  "処理": [
    "日本語の文字列と空文字列を追加する",
    "追加した文字列が true になることを確かめる",
    "似ているが違う文字列（1 バイト違い）は、この小さなフィルタでは false になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": [ "1 バイト違いの判定は偶然の偽陽性が起きうるため、十分に大きいビット数で確かめる" ]
}
*/
void test_utf8_and_edge_strings() {
  jp_bloom_filter::bloom_filter filter(1 << 16, 5);
  filter.insert("東京都");
  filter.insert("こんにちは");
  filter.insert("");
  expect_true(filter.possibly_contains("東京都"), "日本語の文字列は true");
  expect_true(filter.possibly_contains("こんにちは"), "ひらがなは true");
  expect_true(filter.possibly_contains(""), "空文字列は true");
  expect_true(!filter.possibly_contains("東京府"), "1 文字違いは false（偽陽性の余地が小さい大きさ）");
}

/*
{
  "責務": { "test_bit_count_not_multiple_of_64": "ビット数が 64 の倍数でないときも正しく動くことを検査する" },
  "処理": [
    "m = 100（64 の倍数でない）、k = 3 のフィルタを作る",
    "文字列を追加し、追加した文字列が true になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": [ "語の端の余りビットが範囲外に書かれないことを、ASan で確かめる" ]
}
*/
void test_bit_count_not_multiple_of_64() {
  jp_bloom_filter::bloom_filter filter(100, 3);
  for (int i = 0; i < 20; ++i) {
    filter.insert("small-" + std::to_string(i));
  }
  bool all_found = true;
  for (int i = 0; i < 20; ++i) {
    all_found = all_found && filter.possibly_contains("small-" + std::to_string(i));
  }
  expect_true(all_found, "m=100 でも追加した文字列は true");
}

/*
{
  "責務": { "test_expected_rate_formula": "偽陽性率の近似式の値と単調性を検査する" },
  "処理": [
    "n = 0 のとき 0 になることを確かめる",
    "m = 10000、k = 7、n = 1000 の値が (1 - e^{-0.7})^7 ≒ 0.00819 に近いことを確かめる",
    "件数が増えると、偽陽性率の近似値も増えることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void test_expected_rate_formula() {
  jp_bloom_filter::bloom_filter filter(10000, 7);
  expect_near(filter.expected_false_positive_rate(0), 0.0, 1e-12, "n=0 の近似値は 0");
  expect_near(filter.expected_false_positive_rate(1000), 0.008193722, 1e-6,
              "m=10000,k=7,n=1000 の近似値");
  expect_true(filter.expected_false_positive_rate(100) <
                  filter.expected_false_positive_rate(1000),
              "件数が増えると近似値も増える");
}

/*
{
  "責務": { "test_measured_rate_matches_formula": "実際の偽陽性率が近似式と大きくずれないことを、乱数の入力で確かめる" },
  "処理": [
    "m = 10000、k = 7、n = 1000 で偽陽性率を実測し、近似値と比べる",
    "m = 20000、k = 5、n = 3000 でも同じ比較をする",
    "差が近似値の 20% 以内であることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": [
    "乱数の種を固定しているので、結果は毎回同じになる",
    "調べる件数は 100000 件。近似値 0.0082 に対して、標準偏差は約 3% 程度"
  ]
}
*/
void test_measured_rate_matches_formula() {
  {
    jp_bloom_filter::bloom_filter filter(10000, 7);
    // 近似値
    const double expected = filter.expected_false_positive_rate(1000);
    // 実測値
    const double actual = measure_false_positive_rate(filter, 1000, 100000, 20261223u);
    expect_near(actual, expected, expected * 0.2, "実測と近似（m=10000,k=7,n=1000）");
  }
  {
    jp_bloom_filter::bloom_filter filter(20000, 5);
    // 近似値
    const double expected = filter.expected_false_positive_rate(3000);
    // 実測値
    const double actual = measure_false_positive_rate(filter, 3000, 100000, 1234u);
    expect_near(actual, expected, expected * 0.2, "実測と近似（m=20000,k=5,n=3000）");
  }
}

}  // namespace

/*
{
  "責務": { "main": "全テストを実行し、件数と結果を表示する" },
  "処理": [
    "各テストを順に実行する",
    "検査数と失敗数を表示する",
    "失敗が 1 つでもあれば 1 を返す"
  ],
  "引数": {},
  "戻り値": {
    "exit_code": "失敗が無ければ 0、あれば 1"
  },
  "副作用": {
    "標準出力": "検査数と結果を表示する",
    "標準エラー": "失敗した検査の名前を表示する"
  },
  "エラー": {},
  "補足": []
}
*/
int main() {
  test_invalid_arguments();
  test_no_false_negatives();
  test_utf8_and_edge_strings();
  test_bit_count_not_multiple_of_64();
  test_expected_rate_formula();
  test_measured_rate_matches_formula();

  std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
  if (g_failures == 0) {
    std::printf("jp_bloom_filter tests: OK\n");
    return 0;
  }
  return 1;
}
