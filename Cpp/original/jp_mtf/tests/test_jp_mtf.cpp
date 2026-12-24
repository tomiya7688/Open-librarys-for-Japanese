#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <random>
#include <string>
#include <string_view>
#include <vector>

#include "jp_mtf.hpp"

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
      std::fprintf(stderr, "FAIL: %s (%s:%d)\n", #cond, __FILE__, __LINE__);   \
    }                                                                          \
  } while (0)

/*
{
  "責務": { "reference_encode": "検査用に、素直な実装で move-to-front
符号化を行う" }, "処理": [ "std::vector<int> で 0〜255 の昇順のリストを作る",
    "各バイトの位置を線形探索で求め、erase と insert で先頭へ移す"
  ],
  "引数": {
    "text": "符号化するバイト列"
  },
  "戻り値": { "codes": "符号の列（検査の期待値）" },
  "副作用": {},
  "エラー": {},
  "補足": ["ライブラリ本体と別の書き方で、結果を照合するために使う"]
}
*/
std::vector<std::uint8_t> reference_encode(std::string_view text) {
  std::vector<int> list(256);
  for (int i = 0; i < 256; ++i) {
    list[static_cast<std::size_t>(i)] = i;
  }
  std::vector<std::uint8_t> codes;
  for (char ch : text) {
    const int value = static_cast<unsigned char>(ch);
    const auto it = std::find(list.begin(), list.end(), value);
    codes.push_back(static_cast<std::uint8_t>(it - list.begin()));
    list.erase(it);
    list.insert(list.begin(), value);
  }
  return codes;
}

/*
{
  "責務": { "test_known_examples": "既知の例（banana
や単純な列）の符号を、手で求めた値と照合する" }, "処理": [ "banana
を符号化し、{98, 98, 110, 1, 1, 1} と一致するかを調べる", "aaaa と NUL・0xFF
の符号を調べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["banana の値は、初期リスト 0〜255 から 1 文字ずつ手で追って求めた"]
}
*/
void test_known_examples() {
  const std::vector<std::uint8_t> banana{98, 98, 110, 1, 1, 1};
  CHECK(jp_mtf::mtf_encode("banana") == banana);
  CHECK(jp_mtf::mtf_decode(banana) == "banana");
  // 同じ文字の連続は 2 回目以降が 0 になる
  CHECK(jp_mtf::mtf_encode("aaaa") == (std::vector<std::uint8_t>{97, 0, 0, 0}));
  // NUL は位置 0、0xFF は位置 255
  const std::string nul_ff(std::string{'\0', '\xff'});
  CHECK(jp_mtf::mtf_encode(nul_ff) == (std::vector<std::uint8_t>{0, 255}));
  CHECK(jp_mtf::mtf_decode({0, 255}) == nul_ff);
}

/*
{
  "責務": { "test_edge_cases": "空の入力と、大きさが 1 の入力を検査する" },
  "処理": [
    "空の文字列を符号化・復号すると、空になることを確かめる",
    "1 バイトの入力は、その値がそのまま符号になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_edge_cases() {
  CHECK(jp_mtf::mtf_encode("").empty());
  CHECK(jp_mtf::mtf_decode({}).empty());
  CHECK(jp_mtf::mtf_encode("A") == (std::vector<std::uint8_t>{65}));
  CHECK(jp_mtf::mtf_decode({65}) == "A");
}

/*
{
  "責務": { "test_japanese":
"日本語（UTF-8）の入力で、符号化と復号が往復することを確かめる" }, "処理": [
    "「あいうえお」と「日本語のテキスト」を符号化し、参照実装の結果と照合する",
    "符号化した結果を復号し、元の文字列に戻るかを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["UTF-8 の 1 文字は 3 バイトとして扱う"]
}
*/
void test_japanese() {
  const std::string samples[] = {"あいうえお", "日本語のテキスト",
                                 "ああああ和和和"};
  for (const std::string &s : samples) {
    const auto codes = jp_mtf::mtf_encode(s);
    CHECK(codes == reference_encode(s));
    CHECK(codes.size() == s.size());
    CHECK(jp_mtf::mtf_decode(codes) == s);
  }
}

/*
{
  "責務": { "test_all_byte_values": "0〜255
の全バイト値を含む列で往復を確かめる" }, "処理": [ "0〜255
の昇順の列と、その逆順の列を符号化して復号する",
    "復号結果が元の列と一致するかを調べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["昇順の列は、符号が 0〜255 の並びになる"]
}
*/
void test_all_byte_values() {
  std::string ascending;
  std::string descending;
  for (int i = 0; i < 256; ++i) {
    ascending.push_back(static_cast<char>(i));
    descending.push_back(static_cast<char>(255 - i));
  }
  const auto codes_asc = jp_mtf::mtf_encode(ascending);
  // 昇順の列では、k 番目のバイト k がリストの位置 k にあるので、符号は 0, 1,
  // ..., 255 になる
  std::vector<std::uint8_t> expected_asc;
  for (int i = 0; i < 256; ++i) {
    expected_asc.push_back(static_cast<std::uint8_t>(i));
  }
  CHECK(codes_asc == expected_asc);
  CHECK(jp_mtf::mtf_decode(codes_asc) == ascending);
  CHECK(jp_mtf::mtf_decode(jp_mtf::mtf_encode(descending)) == descending);
}

/*
{
  "責務": { "test_random_against_reference":
"乱数の列で、参照実装との一致と往復を確かめる" }, "処理": [
    "固定の乱数種で、長さ 0〜300 のバイト列を 300 回作る",
    "一般の列と小さい文字集合の列を、それぞれ参照実装と照合する",
    "符号化したものを復号し、元の列に戻るかを調べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["乱数の種は固定し、失敗を再現できるようにする"]
}
*/
void test_random_against_reference() {
  std::mt19937 rng(20261223u);
  std::uniform_int_distribution<int> any_byte(0, 255);
  std::uniform_int_distribution<int> small_alphabet(0, 3);
  std::uniform_int_distribution<std::size_t> length(0, 300);
  for (int iter = 0; iter < 300; ++iter) {
    // 半分は全バイト値、残りは 4 種類の文字だけの列にする
    const bool small = (iter % 2) == 1;
    const std::size_t n = length(rng);
    std::string text;
    text.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
      const int v = small ? small_alphabet(rng) * 85 : any_byte(rng);
      text.push_back(static_cast<char>(v));
    }
    const auto codes = jp_mtf::mtf_encode(text);
    CHECK(codes == reference_encode(text));
    CHECK(jp_mtf::mtf_decode(codes) == text);
  }
}

/*
{
  "責務": { "test_japanese_aliases":
"日本語の別名が、本来の関数と同じ結果を返すことを確かめる" }, "処理": [
    "前向き符号化と mtf_encode の結果を照合する",
    "復号と mtf_decode の結果を照合する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_japanese_aliases() {
  const std::string text = "banana はバナナ";
  CHECK(jp_mtf::前向き符号化(text) == jp_mtf::mtf_encode(text));
  CHECK(jp_mtf::復号(jp_mtf::前向き符号化(text)) == text);
}

} // namespace

/*
{
  "責務": { "main": "jp_mtf ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "既知の例、空の入力、日本語、全バイト値、乱数との比較、別名の検査を順に実行する",
    "検査数と失敗数を表示し、失敗があれば 1 を返す"
  ],
  "引数": {},
  "戻り値": { "status": "全部成功なら 0、失敗が 1 つでもあれば 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する", "標準エラー":
"失敗した検査の式を表示する" }, "エラー": {}, "補足": []
}
*/
int main() {
  test_known_examples();
  test_edge_cases();
  test_japanese();
  test_all_byte_values();
  test_random_against_reference();
  test_japanese_aliases();
  std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
