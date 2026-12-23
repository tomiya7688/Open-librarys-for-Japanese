#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_shift_and.hpp"

namespace {

// 実行した検査の数
int g_checks = 0;
// 失敗した検査の数
int g_failures = 0;

/*
{
  "責務": { "check": "真偽の検査を 1 件行い、失敗を記録する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、標準エラーに検査名と場所を表示する"
  ],
  "引数": {
    "ok": "検査の結果（真なら成功）",
    "label": "失敗時に表示する検査の式",
    "file": "検査の場所（ファイル名）",
    "line": "検査の場所（行番号）"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に式と場所を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["通常は CHECK マクロ経由で呼ぶ"]
}
*/
void check(bool ok, const char *label, const char *file, int line) {
  ++g_checks;
  if (!ok) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s (%s:%d)\n", label, file, line);
  }
}

// 真偽の検査マクロ。式の文字列と場所を一緒に記録する
#define CHECK(cond) check((cond), #cond, __FILE__, __LINE__)

/*
{
  "責務": { "check_positions": "一致位置の列が期待どおりかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "列の長さと各要素が一致するかを確かめる",
    "一致しなければ失敗数を増やし、標準エラーに実際の列を表示する"
  ],
  "引数": {
    "actual": "実際の一致位置の列",
    "expected": "期待する一致位置の列",
    "label": "失敗時に表示する検査名"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と実際の列を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": []
}
*/
void check_positions(const std::vector<std::size_t> &actual,
                     const std::vector<std::size_t> &expected,
                     const char *label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: actual=[", label);
    for (std::size_t v : actual) {
      std::fprintf(stderr, "%zu,", v);
    }
    std::fprintf(stderr, "] expected=%zu items\n", expected.size());
  }
}

/*
{
  "責務": { "expect_invalid": "関数が std::invalid_argument を投げることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "与えられた関数を呼び、std::invalid_argument が投げられたかを確かめる",
    "投げられなければ、または別の例外なら失敗数を増やす"
  ],
  "引数": {
    "f": "検査する処理（引数なしで呼ぶ関数オブジェクト）",
    "label": "失敗時に表示する検査名"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["他の例外は、ここでは捕まえずに失敗として扱う"]
}
*/
template <typename F>
void expect_invalid(F f, const char *label) {
  ++g_checks;
  try {
    f();
  } catch (const std::invalid_argument &) {
    return;
  } catch (...) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: wrong exception type\n", label);
    return;
  }
  ++g_failures;
  std::fprintf(stderr, "FAIL: %s: no exception\n", label);
}

/*
{
  "責務": { "encode_utf8": "コードポイントの列を UTF-8 の文字列へ変換する（テスト用の独立した実装）" },
  "処理": [
    "コードポイントの大きさに応じて 1〜4 バイトに分ける",
    "各バイトを連結して返す"
  ],
  "引数": {
    "cps": "変換するコードポイントの列（すべて有効な値）"
  },
  "戻り値": "UTF-8 のバイト列",
  "副作用": [],
  "エラー": {},
  "補足": ["検査用の入力を作るためだけに使う。ライブラリの decode と独立させている"]
}
*/
std::string encode_utf8(const std::vector<std::uint32_t> &cps) {
  std::string out;
  for (std::uint32_t cp : cps) {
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
  }
  return out;
}

/*
{
  "責務": { "naive_find": "直接探索で、コードポイント列の一致位置をすべて求める（正解の基準）" },
  "処理": [
    "本文の各開始位置について、パターンの全文字が一致するかを比べる",
    "一致した開始位置を昇順に集める"
  ],
  "引数": {
    "text": "本文のコードポイント列",
    "pattern": "パターンのコードポイント列（空でないこと）"
  },
  "戻り値": "一致する開始位置の列",
  "副作用": [],
  "エラー": {},
  "補足": ["計算量は本文の長さ × パターンの長さであり、小さな検査にだけ使う"]
}
*/
std::vector<std::size_t> naive_find(const std::vector<std::uint32_t> &text,
                                    const std::vector<std::uint32_t> &pattern) {
  std::vector<std::size_t> out;
  if (pattern.size() > text.size()) {
    return out;
  }
  for (std::size_t s = 0; s + pattern.size() <= text.size(); ++s) {
    bool same = true;
    for (std::size_t k = 0; k < pattern.size(); ++k) {
      if (text[s + k] != pattern[k]) {
        same = false;
        break;
      }
    }
    if (same) {
      out.push_back(s);
    }
  }
  return out;
}

/*
{
  "責務": { "test_basic": "ASCII と日本語の基本的な一致位置を検査する" },
  "処理": [
    "重なる一致、先頭・末尾の一致、複数回の一致を確かめる",
    "位置がバイトではなくコードポイント単位であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_basic() {
  check_positions(shift_and::find_all("abcabc", "abc"), {0, 3}, "abc in abcabc");
  check_positions(shift_and::find_all("aaaa", "aa"), {0, 1, 2}, "overlap aa");
  check_positions(shift_and::find_all("abcdef", "abc"), {0}, "prefix at start");
  check_positions(shift_and::find_all("abcdef", "def"), {3}, "suffix at end");
  check_positions(shift_and::find_all("aXa", "a"), {0, 2}, "single char pattern");
  check_positions(shift_and::find_all("東京都東京都", "東京"), {0, 3},
                  "kanji codepoint positions");
  check_positions(shift_and::find_all("xyzあ", "あ"), {3}, "kana at end");
  check_positions(shift_and::find_all("😀a😀", "😀"), {0, 2}, "4-byte char");
  check_positions(shift_and::find_all("ひらがなカタカナ", "カタ"), {4},
                  "katakana after hiragana");
  check_positions(shift_and::find_all("", "a"), {}, "empty text");
  check_positions(shift_and::find_all("abc", "abcd"), {}, "pattern longer than text");
  check_positions(shift_and::find_all("abc", "d"), {}, "not found");

  CHECK(!shift_and::find_first("abc", "d").has_value());
  CHECK(shift_and::find_first("abcabc", "bc").value_or(999) == 1);
  CHECK(shift_and::find_first("東京都東京都", "東京").value_or(999) == 0);
  CHECK(shift_and::find_first("", "a") == std::nullopt);
}

/*
{
  "責務": { "test_boundaries": "パターン長の境界（1・64・65・0）を検査する" },
  "処理": [
    "長さ 1 のパターンが一致することを確かめる",
    "長さちょうど 64 のパターンが先頭・中・末尾で一致することを確かめる",
    "長さ 0 と 65 のパターンが例外になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_boundaries() {
  // 長さ 64 のパターン（かな・漢字・ASCII を混ぜる）
  std::vector<std::uint32_t> p64;
  for (std::size_t i = 0; i < 64; ++i) {
    switch (i % 3) {
      case 0:
        p64.push_back(0x3042U);  // あ
        break;
      case 1:
        p64.push_back(0x6F22U);  // 漢
        break;
      default:
        p64.push_back(static_cast<std::uint32_t>('a' + (i % 26)));
        break;
    }
  }
  const std::string pat64 = encode_utf8(p64);
  check_positions(shift_and::find_all(pat64, pat64), {0}, "64 chars equal text");
  check_positions(shift_and::find_all("x" + pat64 + "y", pat64), {1},
                  "64 chars in middle");
  check_positions(shift_and::find_all("x" + pat64, pat64), {1},
                  "64 chars at end");
  check_positions(shift_and::find_all(pat64 + "x", pat64), {0},
                  "64 chars at start");
  // 63 文字の本文では一致しない
  check_positions(shift_and::find_all(pat64.substr(0, pat64.size() - 3), pat64), {},
                  "64 chars longer than text");

  // 長さ 1 のパターン
  check_positions(shift_and::find_all("あ", "あ"), {0}, "single kana");

  expect_invalid([] { (void)shift_and::find_all("abc", ""); }, "empty pattern");
  expect_invalid([] { (void)shift_and::find_first("abc", ""); }, "empty pattern first");

  std::vector<std::uint32_t> p65 = p64;
  p65.push_back(static_cast<std::uint32_t>('z'));
  const std::string pat65 = encode_utf8(p65);
  expect_invalid([&] { (void)shift_and::find_all("abc", pat65); }, "65 code points");
  expect_invalid([&] { (void)shift_and::find_first(pat65, pat65); }, "65 code points first");
}

/*
{
  "責務": { "test_invalid_utf8": "不正な UTF-8 が、本文とパターンの両方で例外になることを検査する" },
  "処理": [
    "不正な先頭バイト・途中で切れた列・過長形式・サロゲート・範囲外を与える",
    "本文とパターンのどちらでも std::invalid_argument になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_invalid_utf8() {
  const std::string bad_cases[] = {
      std::string("\xFF", 1),          // 不正な先頭バイト
      std::string("\x80", 1),          // 継続バイトだけ
      std::string("\xE3\x81", 2),      // 途中で切れた 3 バイト列
      std::string("\xC0\xAF", 2),      // 過長形式
      std::string("\xED\xA0\x80", 3),  // サロゲート
      std::string("\xF4\x90\x80\x80", 4),  // 0x10FFFF を超える
      std::string("a\xE3" "x", 3),     // 続きのないバイト
  };
  for (const std::string &bad : bad_cases) {
    expect_invalid([&] { (void)shift_and::find_all(bad, "a"); }, "invalid text");
    expect_invalid([&] { (void)shift_and::find_first(bad, "a"); }, "invalid text first");
    expect_invalid([&] { (void)shift_and::find_all("abc", bad); }, "invalid pattern");
  }
}

/*
{
  "責務": { "test_random": "乱数の入力で、直接探索と結果が一致することを検査する" },
  "処理": [
    "小さな文字集合（ASCII・かな・漢字・4 バイト文字）で本文を作る",
    "パターンは本文の部分列か、ランダムな列にする",
    "find_all は直接探索と、find_first は先頭の一致と比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["乱数の種を固定し、結果を再現できるようにする"]
}
*/
void test_random() {
  const std::vector<std::uint32_t> alphabet = {'a', 'b', 0x3042U, 0x6F22U, 0x1F600U};
  std::mt19937 rng(20261223U);
  std::uniform_int_distribution<std::size_t> pick_alpha(0, alphabet.size() - 1);
  std::uniform_int_distribution<std::size_t> pick_text_len(0, 80);
  std::uniform_int_distribution<std::size_t> pick_pat_len(1, 64);
  std::uniform_int_distribution<int> coin(0, 1);

  for (int iter = 0; iter < 3000; ++iter) {
    std::vector<std::uint32_t> text;
    const std::size_t tn = pick_text_len(rng);
    for (std::size_t i = 0; i < tn; ++i) {
      text.push_back(alphabet[pick_alpha(rng)]);
    }

    std::vector<std::uint32_t> pat;
    if (!text.empty() && coin(rng) == 0) {
      // 本文の部分列をパターンにする（一致が必ずある）
      std::uniform_int_distribution<std::size_t> pick_start(0, text.size() - 1);
      const std::size_t start = pick_start(rng);
      const std::size_t max_len = std::min<std::size_t>(64, text.size() - start);
      std::uniform_int_distribution<std::size_t> pick_len(1, max_len);
      const std::size_t len = pick_len(rng);
      pat.assign(text.begin() + static_cast<std::ptrdiff_t>(start),
                 text.begin() + static_cast<std::ptrdiff_t>(start + len));
    } else {
      const std::size_t len = pick_pat_len(rng);
      for (std::size_t i = 0; i < len; ++i) {
        pat.push_back(alphabet[pick_alpha(rng)]);
      }
    }

    const std::string t_bytes = encode_utf8(text);
    const std::string p_bytes = encode_utf8(pat);
    const std::vector<std::size_t> expected = naive_find(text, pat);
    check_positions(shift_and::find_all(t_bytes, p_bytes), expected, "random find_all");

    const std::optional<std::size_t> first = shift_and::find_first(t_bytes, p_bytes);
    if (expected.empty()) {
      CHECK(!first.has_value());
    } else {
      CHECK(first.has_value() && *first == expected.front());
    }
  }
}

}  // namespace

int main() {
  test_basic();
  test_boundaries();
  test_invalid_utf8();
  test_random();

  std::printf("検査件数: %d, 失敗件数: %d\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
