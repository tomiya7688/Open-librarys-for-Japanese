#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "jp_space_saving.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check": "条件が真であることを検査する" },
  "処理": ["検査数を 1 増やす", "条件が偽なら失敗数を増やし、標準エラーに検査名を表示する"],
  "引数": {
    "ok": "検査する条件。真なら成功",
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
void check(bool ok, const std::string& label) {
  ++g_checks;
  if (!ok) {
    ++g_failures;
    std::fprintf(stderr, "FAILED: %s\n", label.c_str());
  }
}

/*
{
  "責務": { "test_exact_under_capacity": "容量以下の要素だけなら、推定値が正確な頻度と一致することを検査する" },
  "処理": [
    "容量 3 で 3 種類の要素を追加する",
    "各要素の回数と、未登録の要素の回数 0 を検査する",
    "top の並びと回数を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_exact_under_capacity() {
  jp_space_saving::space_saving<std::string> ss(3);
  for (const char* s : {"a", "b", "a", "c", "a", "b"}) {
    ss.add(s);
  }
  check(ss.count("a") == 3, "容量以下: a の回数は 3");
  check(ss.count("b") == 2, "容量以下: b の回数は 2");
  check(ss.count("c") == 1, "容量以下: c の回数は 1");
  check(ss.count("d") == 0, "容量以下: 未登録の d は 0");

  auto top = ss.top(3);
  check(top.size() == 3, "容量以下: top(3) は 3 件");
  if (top.size() == 3) {
    check(top[0].first == "a" && top[0].second == 3, "容量以下: 1 位は a の 3");
    check(top[1].first == "b" && top[1].second == 2, "容量以下: 2 位は b の 2");
    check(top[2].first == "c" && top[2].second == 1, "容量以下: 3 位は c の 1");
  }
}

/*
{
  "責務": { "test_replacement_rule": "満杯のとき、最小の要素が置き換えられ、回数が最小 + 1 になることを検査する" },
  "処理": [
    "容量 2 で a を 2 回、b を 1 回追加する",
    "c を追加し、最小の b が外れて c の回数が 2 になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_replacement_rule() {
  jp_space_saving::space_saving<std::string> ss(2);
  ss.add("a");
  ss.add("a");
  ss.add("b");
  ss.add("c");
  check(ss.count("b") == 0, "置換: 最小の b は外れる");
  check(ss.count("c") == 2, "置換: c は最小 1 + 1 = 2");
  check(ss.count("a") == 2, "置換: a は残る");

  auto top = ss.top(2);
  // 同点 (2, a) と (2, c) は要素の昇順で a が先
  check(top.size() == 2 && top[0].first == "a" && top[1].first == "c",
        "置換: 同点は要素の昇順で並ぶ");
}

/*
{
  "責務": { "test_zero_capacity_throws": "容量 0 のとき std::invalid_argument が投げられることを検査する" },
  "処理": ["容量 0 で構築を試みる", "例外の型を検査する"],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_zero_capacity_throws() {
  bool thrown = false;
  try {
    jp_space_saving::space_saving<int> ss(0);
    (void)ss;
  } catch (const std::invalid_argument&) {
    thrown = true;
  }
  check(thrown, "容量 0 は std::invalid_argument");
}

/*
{
  "責務": { "test_skewed_top_survives": "上限の範囲内で偏りのある列でも、頻出の要素が上位に残ることを検査する" },
  "処理": [
    "容量 4 で、要素 x を毎回追加しつつ、一度きりの要素を 1000 件追加する",
    "x が 1 位に残り、推定回数が真の 1000 以上であることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_skewed_top_survives() {
  jp_space_saving::space_saving<std::string> ss(4);
  for (int i = 0; i < 1000; ++i) {
    ss.add("x");
    ss.add("u" + std::to_string(i));
  }
  auto top = ss.top(1);
  check(top.size() == 1 && top[0].first == "x", "偏り: x が 1 位に残る");
  check(ss.count("x") >= 1000, "偏り: x の推定値は真の 1000 以上");
}

/*
{
  "責務": { "test_overestimate_only": "登録中の要素の推定値が、真の出現回数以上になることを検査する" },
  "処理": [
    "線形合同法で決まる擬似乱数の列を、容量 5 で追加する",
    "真の回数を別に数え、登録中の要素ごとに推定値が真の値以上であることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": ["擬似乱数の種を固定するので、結果は毎回同じになる"]
}
*/
void test_overestimate_only() {
  jp_space_saving::space_saving<int> ss(5);
  std::map<int, std::size_t> truth;
  // 種を固定した線形合同法。値の範囲は 0 から 19
  std::uint32_t state = 12345u;
  for (int i = 0; i < 2000; ++i) {
    state = state * 1103515245u + 12345u;
    const int v = static_cast<int>((state >> 16) % 20u);
    ss.add(v);
    ++truth[v];
  }
  bool all_over = true;
  for (const auto& entry : ss.top(5)) {
    if (entry.second < truth[entry.first]) {
      all_over = false;
    }
  }
  check(all_over, "過大推定: 登録中の要素は真の回数以上");
  check(ss.top(5).size() == 5, "過大推定: 登録数は容量の 5 件");
}

/*
{
  "責務": { "test_top_edge_cases": "top の境界（k が 0、k が登録数より大きい）を検査する" },
  "処理": [
    "要素 2 件を入れた集計器で top(0) が空であることを検査する",
    "top(10) が登録数の 2 件だけ返すことを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査結果を記録する" },
  "エラー": {},
  "補足": []
}
*/
void test_top_edge_cases() {
  jp_space_saving::space_saving<int> ss(5);
  ss.add(1);
  ss.add(2);
  check(ss.top(0).empty(), "境界: top(0) は空");
  check(ss.top(10).size() == 2, "境界: top(10) は登録数の 2 件");
}

}  // namespace

int main() {
  test_exact_under_capacity();
  test_replacement_rule();
  test_zero_capacity_throws();
  test_skewed_top_survives();
  test_overestimate_only();
  test_top_edge_cases();

  std::printf("検査 %d 件, 失敗 %d 件\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
