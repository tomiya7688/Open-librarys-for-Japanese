#include <cmath>
#include <cstddef>
#include <cstdio>
#include <stdexcept>
#include <string>

#include "jp_hyperloglog.hpp"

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
    "condition": "検査する条件",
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
void expect_true(bool condition, const char* label) {
  ++g_checks;
  if (!condition) {
    ++g_failures;
    std::fprintf(stderr, "失敗: %s\n", label);
  }
}

/*
{
  "責務": { "expect_near": "推定値が期待値の許容範囲内にあるかを検査する" },
  "処理": [
    "実際の値と期待値の差の絶対値を求める",
    "差が許容誤差以下なら成功とする",
    "失敗なら両方の値を標準エラーに表示する"
  ],
  "引数": {
    "actual": "実際の値（推定値）",
    "expected": "期待する値",
    "tolerance": "許容する差の絶対値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["相対誤差ではなく、絶対誤差で比べる"]
}
*/
void expect_near(double actual, double expected, double tolerance, const char* label) {
  ++g_checks;
  if (std::fabs(actual - expected) > tolerance) {
    ++g_failures;
    std::fprintf(stderr, "失敗: %s（実際 %.4f、期待 %.4f、許容 %.4f）\n", label, actual, expected, tolerance);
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
    "f": "検査する処理（例外を投げることが期待される）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["テンプレートにして、どの呼び出し可能な型でも使えるようにしている"]
}
*/
template <typename F>
void expect_invalid_argument(F f, const char* label) {
  ++g_checks;
  try {
    f();
    ++g_failures;
    std::fprintf(stderr, "失敗: %s（例外が投げられなかった）\n", label);
  } catch (const std::invalid_argument&) {
    // 期待どおりの例外なので成功
  } catch (...) {
    ++g_failures;
    std::fprintf(stderr, "失敗: %s（別の例外が投げられた）\n", label);
  }
}

/*
{
  "責務": { "test_empty_estimate_is_zero": "追加していないカウンタの推定値が 0 に近いことを検査する" },
  "処理": [
    "精度 12 のカウンタを作る",
    "推定値を求め、0 との差が 1 未満であることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["線形計数の補正により、空のときは正確に 0 になる"]
}
*/
void test_empty_estimate_is_zero() {
  // 何も追加していないカウンタ
  jp_hyperloglog::hyperloglog counter(12);
  expect_near(counter.estimate(), 0.0, 1.0, "空のカウンタの推定値は 0 に近い");
}

/*
{
  "責務": { "test_known_count_within_error": "既知の件数（1000 件・100000 件）の推定値が誤差の目安の範囲に入ることを検査する" },
  "処理": [
    "精度 12 のカウンタに 1000 件の異なる文字列を追加し、推定値が 1000 の 5 % 以内か検査する",
    "精度 14 のカウンタに 100000 件を追加し、推定値が 100000 の 5 % 以内か検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": [
    "標準誤差は 1.04 / sqrt(m) なので、精度 12 は約 1.6 %、精度 14 は約 0.8 %",
    "5 % は精度 12 で約 3 シグマ、精度 14 で約 6 シグマに当たる"
  ]
}
*/
void test_known_count_within_error() {
  // 精度 12 で 1000 件
  jp_hyperloglog::hyperloglog small(12);
  for (int i = 0; i < 1000; ++i) {
    small.add("item-" + std::to_string(i));
  }
  expect_near(small.estimate(), 1000.0, 50.0, "1000 件の推定値が 5 % 以内");

  // 精度 14 で 100000 件
  jp_hyperloglog::hyperloglog large(14);
  for (int i = 0; i < 100000; ++i) {
    large.add("item-" + std::to_string(i));
  }
  expect_near(large.estimate(), 100000.0, 5000.0, "100000 件の推定値が 5 % 以内");
}

/*
{
  "責務": { "test_duplicates_do_not_change_estimate": "同じ要素を何度追加しても推定値が変わらないことを検査する" },
  "処理": [
    "精度 12 のカウンタに 1000 件を追加し、推定値を記録する",
    "同じ 1000 件をもう一度追加し、推定値が記録と一致することを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["レジスタの最大値だけを残すため、同じ要素の追加は状態を変えない"]
}
*/
void test_duplicates_do_not_change_estimate() {
  // 1 回目の追加
  jp_hyperloglog::hyperloglog counter(12);
  for (int i = 0; i < 1000; ++i) {
    counter.add("dup-" + std::to_string(i));
  }
  // 1 回目の推定値
  const double first = counter.estimate();
  // 同じ要素を 3 回まで追加する
  for (int round = 0; round < 3; ++round) {
    for (int i = 0; i < 1000; ++i) {
      counter.add("dup-" + std::to_string(i));
    }
  }
  expect_near(counter.estimate(), first, 0.0, "同じ要素の再追加で推定値が変わらない");
}

/*
{
  "責務": { "test_merge_equals_single_counter": "2 つのカウンタを merge した結果が、全部を 1 つに入れた結果と一致することを検査する" },
  "処理": [
    "a に 0〜999、b に 500〜1499 を入れる",
    "全部（0〜1499）を 1 つのカウンタ単体に入れる",
    "a に b を merge し、単体の推定値と一致することを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["レジスタが同じ状態になるため、推定値は完全に一致する"]
}
*/
void test_merge_equals_single_counter() {
  // 前半と後半が一部重なる 2 つのカウンタ
  jp_hyperloglog::hyperloglog a(12);
  jp_hyperloglog::hyperloglog b(12);
  // 全部を 1 つに入れる比較用のカウンタ
  jp_hyperloglog::hyperloglog whole(12);
  for (int i = 0; i < 1000; ++i) {
    a.add("m-" + std::to_string(i));
    whole.add("m-" + std::to_string(i));
  }
  for (int i = 500; i < 1500; ++i) {
    b.add("m-" + std::to_string(i));
    whole.add("m-" + std::to_string(i));
  }
  a.merge(b);
  expect_near(a.estimate(), whole.estimate(), 1e-9, "merge の結果が単体の結果と一致する");
}

/*
{
  "責務": { "test_precision_range": "精度 4 と 16 は受け付け、範囲外の 3 と 17 は例外にすることを検査する" },
  "処理": [
    "精度 4 と 16 で作れることを確かめる",
    "精度 3 と 17 で std::invalid_argument が投げられることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["負の値も範囲外として扱う"]
}
*/
void test_precision_range() {
  // 境界値は例外にならない
  expect_true(jp_hyperloglog::hyperloglog(4).estimate() == 0.0, "精度 4 は作れる");
  expect_true(jp_hyperloglog::hyperloglog(16).estimate() == 0.0, "精度 16 は作れる");
  // 範囲外は std::invalid_argument
  expect_invalid_argument([] { jp_hyperloglog::hyperloglog bad(3); }, "精度 3 は例外");
  expect_invalid_argument([] { jp_hyperloglog::hyperloglog bad(17); }, "精度 17 は例外");
  expect_invalid_argument([] { jp_hyperloglog::hyperloglog bad(-1); }, "負の精度は例外");
}

/*
{
  "責務": { "test_merge_precision_mismatch": "精度の違うカウンタを merge すると std::invalid_argument になることを検査する" },
  "処理": [
    "精度 12 と 13 のカウンタを作る",
    "精度 12 のカウンタに 13 のものを merge し、例外になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外のときは、呼び出し元のカウンタの状態を変えない"]
}
*/
void test_merge_precision_mismatch() {
  // 精度が違う 2 つのカウンタ
  jp_hyperloglog::hyperloglog a(12);
  jp_hyperloglog::hyperloglog b(13);
  expect_invalid_argument([&] { a.merge(b); }, "精度が違う merge は例外");
}

/*
{
  "責務": { "test_empty_string_and_japanese": "空文字列と日本語の文字列を、通常どおり 1 件ずつ数えられることを検査する" },
  "処理": [
    "空文字列を 1 件追加し、推定値が 1 に近いことを検査する",
    "日本語の 3 件（UTF-8 のバイト列）を追加し、推定値を四捨五入すると 3 になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["少数の要素では衝突がほぼ起きないため、誤差は小さい"]
}
*/
void test_empty_string_and_japanese() {
  // 空文字列も 1 つの要素として数える
  jp_hyperloglog::hyperloglog empty_one(12);
  empty_one.add("");
  expect_near(empty_one.estimate(), 1.0, 0.5, "空文字列 1 件の推定値は 1 に近い");

  // 日本語の 3 件（UTF-8 のバイト列）
  jp_hyperloglog::hyperloglog jp(12);
  jp.add("日本語");
  jp.add("ライブラリ");
  jp.add("書記素");
  expect_near(std::round(jp.estimate()), 3.0, 0.0, "日本語 3 件を四捨五入すると 3");
}

}  // namespace

int main() {
  test_empty_estimate_is_zero();
  test_known_count_within_error();
  test_duplicates_do_not_change_estimate();
  test_merge_equals_single_counter();
  test_precision_range();
  test_merge_precision_mismatch();
  test_empty_string_and_japanese();

  std::printf("検査 %d 件中、失敗 %d 件\n", g_checks, g_failures);
  std::printf("%s\n", g_failures == 0 ? "すべて成功" : "失敗あり");
  return g_failures == 0 ? 0 : 1;
}
