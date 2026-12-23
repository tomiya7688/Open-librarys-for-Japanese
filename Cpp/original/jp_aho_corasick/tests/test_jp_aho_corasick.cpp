#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "jp_aho_corasick.hpp"

namespace {

namespace aho = jp_aho_corasick;

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": "一致の列が期待どおりかを検査する",
  "処理": [
    "検査数を 1 増やす",
    "開始位置とパターン番号の組の列を比べ、違えば失敗数を増やす"
  ],
  "引数": {
    "actual": "find_all の結果",
    "expected": "期待する（開始位置, パターン番号）の列",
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
void expect_matches(const std::vector<aho::match> &actual,
                    const std::vector<std::pair<std::size_t, std::size_t>> &expected,
                    const char *label) {
  ++g_checks;
  bool same = actual.size() == expected.size();
  for (std::size_t i = 0; same && i < actual.size(); ++i) {
    same = actual[i].start == expected[i].first && actual[i].pattern == expected[i].second;
  }
  if (!same) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: actual=%zu件 expected=%zu件\n", label, actual.size(),
                 expected.size());
  }
}

/*
{
  "責務": "関数が std::invalid_argument を投げることを検査する",
  "処理": [
    "検査数を 1 増やす",
    "関数を実行し、invalid_argument が投げられれば成功とする",
    "投げられなければ、または別の例外なら失敗数を増やす"
  ],
  "引数": {
    "fn": "例外を投げることを期待する処理",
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
template <typename Fn>
void expect_invalid_argument(Fn fn, const char *label) {
  ++g_checks;
  try {
    fn();
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: 例外が投げられませんでした\n", label);
  } catch (const std::invalid_argument &) {
    // 期待どおり
  } catch (...) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: 想定外の例外です\n", label);
  }
}

/*
{
  "責務": "コードポイントを UTF-8 の文字列に変換する（テスト用）",
  "処理": [
    "値の範囲に応じて 1〜4 バイトに分けて並べる"
  ],
  "引数": {
    "cp": "変換するコードポイント"
  },
  "戻り値": "UTF-8 の文字列",
  "副作用": {},
  "エラー": {},
  "補足": [
    "テストの入力を作るためだけに使います"
  ]
}
*/
std::string encode_utf8(std::uint32_t cp) {
  std::string out;
  if (cp < 0x80U) {
    out.push_back(static_cast<char>(cp));
  } else if (cp < 0x800U) {
    out.push_back(static_cast<char>(0xC0U | (cp >> 6U)));
    out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
  } else if (cp < 0x10000U) {
    out.push_back(static_cast<char>(0xE0U | (cp >> 12U)));
    out.push_back(static_cast<char>(0x80U | ((cp >> 6U) & 0x3FU)));
    out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
  } else {
    out.push_back(static_cast<char>(0xF0U | (cp >> 18U)));
    out.push_back(static_cast<char>(0x80U | ((cp >> 12U) & 0x3FU)));
    out.push_back(static_cast<char>(0x80U | ((cp >> 6U) & 0x3FU)));
    out.push_back(static_cast<char>(0x80U | (cp & 0x3FU)));
  }
  return out;
}

/*
{
  "責務": "直接探索（総当たり）で、全一致を求める（テストの期待値を作る）",
  "処理": [
    "各パターンについて、本文の全開始位置を 1 つずつ比べる",
    "一致した（開始位置, パターン番号）を集め、開始位置、パターン番号の順に並べる"
  ],
  "引数": {
    "patterns": "パターンのコードポイント列",
    "text": "本文のコードポイント列"
  },
  "戻り値": "（開始位置, パターン番号）の列",
  "副作用": {},
  "エラー": {},
  "補足": [
    "計算量は遅いが、結果が正しいことを確かめるための基準です"
  ]
}
*/
std::vector<std::pair<std::size_t, std::size_t>> brute_force(
    const std::vector<std::vector<std::uint32_t>> &patterns,
    const std::vector<std::uint32_t> &text) {
  std::vector<std::pair<std::size_t, std::size_t>> out;
  for (std::size_t p = 0; p < patterns.size(); ++p) {
    const auto &pat = patterns[p];
    if (pat.size() > text.size()) {
      continue;
    }
    for (std::size_t i = 0; i + pat.size() <= text.size(); ++i) {
      bool hit = true;
      for (std::size_t k = 0; hit && k < pat.size(); ++k) {
        hit = text[i + k] == pat[k];
      }
      if (hit) {
        out.emplace_back(i, p);
      }
    }
  }
  std::sort(out.begin(), out.end());
  return out;
}

/*
{
  "責務": "コードポイント列を UTF-8 の文字列に変換する（テスト用）",
  "処理": [
    "各コードポイントを encode_utf8 で変換して連結する"
  ],
  "引数": {
    "cps": "変換するコードポイントの列"
  },
  "戻り値": "UTF-8 の文字列",
  "副作用": {},
  "エラー": {},
  "補足": []
}
*/
std::string join_utf8(const std::vector<std::uint32_t> &cps) {
  std::string out;
  for (std::uint32_t c : cps) {
    out += encode_utf8(c);
  }
  return out;
}

// 検査: 古典的な he・she・his・hers の例
void test_classic_example() {
  const std::vector<std::string> patterns = {"he", "she", "his", "hers"};
  aho::automaton ac(patterns);
  expect_matches(ac.find_all("ushers"), {{1, 1}, {2, 0}, {2, 3}}, "古典例 ushers");
}

// 検査: 重なる一致（aa が aaaa で 3 回）
void test_overlapping() {
  aho::automaton ac({"aa"});
  expect_matches(ac.find_all("aaaa"), {{0, 0}, {1, 0}, {2, 0}}, "重なる一致 aaaa");
}

// 検査: 一方が他方の接頭辞（東・東京・東京都が同じ位置で一致）
void test_prefix_patterns() {
  aho::automaton ac({"東", "東京", "東京都"});
  expect_matches(ac.find_all("東京都庁"), {{0, 0}, {0, 1}, {0, 2}}, "接頭辞の関係 東京都庁");
  expect_matches(ac.find_all("東"), {{0, 0}}, "接頭辞の関係 東");
}

// 検査: 日本語の本文と、開始位置がコードポイント単位であること
void test_japanese_positions() {
  aho::automaton ac({"京都"});
  expect_matches(ac.find_all("東京都京都"), {{1, 0}, {3, 0}}, "日本語 京都");

  // 絵文字（4 バイト）の後ろでも、位置はコードポイント単位で数える
  aho::automaton ac2({"a"});
  expect_matches(ac2.find_all("\xF0\x9F\x98\x80" "a"), {{1, 0}}, "位置は書記素ではなくコードポイント");
}

// 検査: 同じパターンを複数渡すと、それぞれ別の番号で一致する
void test_duplicate_patterns() {
  aho::automaton ac({"a", "a"});
  expect_matches(ac.find_all("a"), {{0, 0}, {0, 1}}, "重複パターン");
}

// 検査: 空の本文、一致なし、空のパターン集合
void test_empty_and_none() {
  aho::automaton ac({"abc"});
  expect_matches(ac.find_all(""), {}, "空の本文");
  expect_matches(ac.find_all("xyz"), {}, "一致なし");

  aho::automaton empty(std::vector<std::string>{});
  expect_matches(empty.find_all("abc"), {}, "パターンが 0 件");
}

// 検査: 不正な入力は std::invalid_argument になる
void test_invalid_inputs() {
  expect_invalid_argument([] { aho::automaton ac({""}); }, "空のパターン");
  expect_invalid_argument([] { aho::automaton ac({"a", ""}); }, "空のパターンが途中にある");
  expect_invalid_argument([] { aho::automaton ac({"\xFF"}); }, "不正な先頭バイト（パターン）");
  expect_invalid_argument([] { aho::automaton ac({"\xE3\x81"}); }, "系列が途中で切れる（パターン）");
  expect_invalid_argument([] { aho::automaton ac({"\xC0\x80"}); }, "過長表現（パターン）");
  expect_invalid_argument([] { aho::automaton ac({"\xED\xA0\x80"}); }, "サロゲート（パターン）");

  aho::automaton ac({"a"});
  expect_invalid_argument([&ac] { (void)ac.find_all("\xFF"); }, "不正な先頭バイト（本文）");
  expect_invalid_argument([&ac] { (void)ac.find_all("a\xE3\x81"); }, "系列が途中で切れる（本文）");
  expect_invalid_argument([&ac] { (void)ac.find_all("\xF4\x90\x80\x80"); }, "U+10FFFF を超える（本文）");
}

// 検査: 乱数の入力で、直接探索との一致を比べる
void test_random_against_brute_force() {
  // 小さな文字集合にすると、重なりや接頭辞の関係が多く現れる
  const std::vector<std::uint32_t> alphabet = {'a', 'b', 0x3042U, 0x3044U, 0x1F600U};
  std::mt19937 rng(12345U);

  for (int round = 0; round < 300; ++round) {
    std::uniform_int_distribution<std::size_t> pattern_count(1, 6);
    std::uniform_int_distribution<std::size_t> pattern_len(1, 4);
    std::uniform_int_distribution<std::size_t> text_len(0, 40);
    std::uniform_int_distribution<std::size_t> pick(0, alphabet.size() - 1);

    std::vector<std::vector<std::uint32_t>> cps_patterns;
    std::vector<std::string> utf8_patterns;
    const std::size_t n = pattern_count(rng);
    for (std::size_t i = 0; i < n; ++i) {
      std::vector<std::uint32_t> pat;
      const std::size_t len = pattern_len(rng);
      for (std::size_t k = 0; k < len; ++k) {
        pat.push_back(alphabet[pick(rng)]);
      }
      cps_patterns.push_back(pat);
      utf8_patterns.push_back(join_utf8(pat));
    }

    std::vector<std::uint32_t> text;
    const std::size_t tn = text_len(rng);
    for (std::size_t i = 0; i < tn; ++i) {
      text.push_back(alphabet[pick(rng)]);
    }

    aho::automaton ac(utf8_patterns);
    expect_matches(ac.find_all(join_utf8(text)), brute_force(cps_patterns, text), "乱数の一致");
  }
}

}  // namespace

int main() {
  test_classic_example();
  test_overlapping();
  test_prefix_patterns();
  test_japanese_positions();
  test_duplicate_patterns();
  test_empty_and_none();
  test_invalid_inputs();
  test_random_against_brute_force();

  std::printf("検査件数: %d, 失敗件数: %d\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
