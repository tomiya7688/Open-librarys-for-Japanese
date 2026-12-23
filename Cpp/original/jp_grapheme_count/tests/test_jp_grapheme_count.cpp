#include <cstddef>
#include <cstdio>
#include <string>
#include <string_view>
#include <vector>

#include "jp_grapheme_count.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_size":
"クラスタ数（または数える値）が期待どおりかを検査する" }, "処理": [ "検査数を 1 増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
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
  "補足": []
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char *label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: actual=%zu expected=%zu\n", label, actual,
                 expected);
  }
}

/*
{
  "責務": { "expect_starts": "開始バイト位置の列が期待どおりかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "列の長さと各要素が一致するかを確かめる",
    "一致しなければ失敗数を増やし、標準エラーに実際の列を表示する"
  ],
  "引数": {
    "actual": "grapheme_boundaries の戻り値",
    "expected": "期待する開始バイト位置の列",
    "label": "失敗時に表示する検査の名前"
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
void expect_starts(const std::vector<std::size_t> &actual,
                   const std::vector<std::size_t> &expected,
                   const char *label) {
  ++g_checks;
  if (actual != expected) {
    ++g_failures;
    std::fprintf(stderr, "FAIL: %s: actual=[", label);
    for (std::size_t i = 0; i < actual.size(); ++i) {
      std::fprintf(stderr, "%s%zu", i == 0 ? "" : ",", actual[i]);
    }
    std::fprintf(stderr, "] expected_size=%zu\n", expected.size());
  }
}

/*
{
  "責務": { "expect_consistent":
"書記素数と開始位置の列の要素数が一致し、位置が正しい範囲で増えていることを検査する"
}, "処理": [ "grapheme_count と grapheme_boundaries.size() が一致するかを確かめる", "先頭が 0 か、位置が厳密に増えているか、全て文字列の長さ未満かを確かめる"
  ],
  "引数": {
    "text": "検査する UTF-8 文字列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["空文字列の場合は、両方とも 0 件であることを確かめる"]
}
*/
void expect_consistent(std::string_view text, const char *label) {
  const std::vector<std::size_t> starts =
      jp_grapheme_count::grapheme_boundaries(text);
  expect_size(jp_grapheme_count::grapheme_count(text), starts.size(), label);

  ++g_checks;
  bool ok = true;
  if (text.empty()) {
    ok = starts.empty();
  } else {
    ok = starts[0] == 0;
    for (std::size_t i = 1; ok && i < starts.size(); ++i) {
      ok = starts[i - 1] < starts[i] && starts[i] < text.size();
    }
  }
  if (!ok) {
    ++g_failures;
    std::fprintf(stderr,
                 "FAIL: %s: start positions are not strictly increasing\n",
                 label);
  }
}

/*
{
  "責務": { "test_empty": "空文字列の書記素数と開始位置が 0 件であることを検査する" }, "処理": [ "grapheme_count(\"\") が 0 であることを確かめる", "grapheme_boundaries(\"\") が空の列であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_empty() {
  expect_size(jp_grapheme_count::grapheme_count(""), 0, "empty count");
  expect_starts(jp_grapheme_count::grapheme_boundaries(""), {},
                "empty boundaries");
}

/*
{
  "責務": { "test_ascii": "ASCII の書記素数が、バイト数と同じになることを検査する" }, "処理": [
    "英数字と記号だけの文字列の書記素数が、バイト数と一致することを確かめる",
    "開始位置が 0, 1, 2, ... と並ぶことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_ascii() {
  const std::string text = "Hello, world 123!";
  expect_size(jp_grapheme_count::grapheme_count(text), text.size(),
              "ascii count equals bytes");

  std::vector<std::size_t> expected;
  for (std::size_t i = 0; i < text.size(); ++i) {
    expected.push_back(i);
  }
  expect_starts(jp_grapheme_count::grapheme_boundaries(text), expected,
                "ascii boundaries");
  expect_consistent(text, "ascii consistent");
}

/*
{
  "責務": { "test_hiragana_combining": "「か」+ 結合点（U+3099）が 1 クラスタになることを検査する" }, "処理": [ "「か」+ U+3099 が 1 クラスタで、開始位置が 0 だけであることを確かめる", "その後に「き」を続けると、2 クラスタになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["「か」は 3 バイト、U+3099 も 3 バイト、「き」は 3 バイト"]
}
*/
void test_hiragana_combining() {
  const std::string ka = "か\u3099";
  expect_size(jp_grapheme_count::grapheme_count(ka), 1,
              "ka + combining voiced mark");
  expect_starts(jp_grapheme_count::grapheme_boundaries(ka), {0},
                "ka + combining boundaries");

  const std::string ki = "か\u3099き";
  expect_size(jp_grapheme_count::grapheme_count(ki), 2, "ka + mark + ki");
  expect_starts(jp_grapheme_count::grapheme_boundaries(ki), {0, 6},
                "ka + mark + ki boundaries");
  expect_consistent(ki, "ka + mark + ki consistent");
}

/*
{
  "責務": { "test_latin_combining": "「e」+ 結合アクセント（U+0301）が 1 クラスタになることを検査する" }, "処理": [ "e + U+0301 が 1 クラスタであることを確かめる", "結合文字が 2 つ続いても 1 クラスタで、後ろの x は別のクラスタになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["U+0301 と U+0302 は、どちらも 2 バイト"]
}
*/
void test_latin_combining() {
  const std::string e_acute = "e\u0301";
  expect_size(jp_grapheme_count::grapheme_count(e_acute), 1, "e + acute");
  expect_starts(jp_grapheme_count::grapheme_boundaries(e_acute), {0},
                "e + acute boundaries");

  const std::string multi = "e\u0301\u0302x";
  expect_size(jp_grapheme_count::grapheme_count(multi), 2, "e + two marks + x");
  expect_starts(jp_grapheme_count::grapheme_boundaries(multi), {0, 5},
                "e + two marks + x boundaries");
}

/*
{
  "責務": { "test_zwj_emoji": "ZWJ で連結した絵文字列が 1 クラスタになることを検査する" }, "処理": [ "家族の絵文字（ZWJ で 3 つ連結）が 1 クラスタであることを確かめる", "その前後に ASCII の文字を置くと、3 クラスタになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["絵文字は 4 バイト、ZWJ は 3 バイト。全体は 18 バイト"]
}
*/
void test_zwj_emoji() {
  const std::string family = "\U0001F468\u200D\U0001F469\u200D\U0001F467";
  expect_size(jp_grapheme_count::grapheme_count(family), 1, "zwj family");
  expect_starts(jp_grapheme_count::grapheme_boundaries(family), {0},
                "zwj family boundaries");

  const std::string wrapped = "a" + family + "b";
  expect_size(jp_grapheme_count::grapheme_count(wrapped), 3,
              "a + zwj family + b");
  expect_starts(jp_grapheme_count::grapheme_boundaries(wrapped), {0, 1, 19},
                "a + zwj family + b boundaries");

  // ZWJ は直前と直後を連結するので、a と b の間の ZWJ でも 1 クラスタになる
  expect_size(jp_grapheme_count::grapheme_count("a\u200Db"), 1, "a + zwj + b");
}

/*
{
  "責務": { "test_variation_selector":
"異体字セレクタ（U+FE0F）が直前の文字に含まれることを検査する" }, "処理": [
    "U+263A + U+FE0F が 1 クラスタであることを確かめる",
    "その後に x を続けると、2 クラスタになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_variation_selector() {
  expect_size(jp_grapheme_count::grapheme_count("\u263A\uFE0F"), 1,
              "smiley + vs16");
  expect_size(jp_grapheme_count::grapheme_count("\u263A\uFE0Fx"), 2,
              "smiley + vs16 + x");
}

/*
{
  "責務": { "test_invalid_utf8": "不正な UTF-8 が例外にならず、1 バイトずつ数えられることを検査する" }, "処理": [
    "単独の続きバイト、途中で切れた列、過剰な長さの符号化、サロゲートを 1 バイトずつ数えることを確かめる", "不正な 1 バイトの後の結合文字が、不正なバイトに含まれないことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外を投げないことは、呼び出しがそのまま完了することで確かめる"]
}
*/
void test_invalid_utf8() {
  expect_size(jp_grapheme_count::grapheme_count("\xFF\xFE"), 2,
              "invalid bytes ff fe");
  expect_starts(jp_grapheme_count::grapheme_boundaries("\xFF\xFE"), {0, 1},
                "invalid bytes boundaries");

  // 「a」の後の続きバイトは、単独の 1 バイトになる
  const std::string stray = "a\x80"
                            "b";
  expect_size(jp_grapheme_count::grapheme_count(stray), 3,
              "stray continuation");

  // 3 バイトの先頭だけで終わっている場合は、2 バイトとも不正
  expect_size(jp_grapheme_count::grapheme_count("\xE3\x81"), 2,
              "truncated sequence");

  // 過剰な長さの符号化（C0 80）は、2 バイトとも不正
  expect_size(jp_grapheme_count::grapheme_count("\xC0\x80"), 2,
              "overlong encoding");

  // サロゲート（U+D800）の符号化は、3 バイトとも不正
  expect_size(jp_grapheme_count::grapheme_count("\xED\xA0\x80"), 3,
              "surrogate encoding");

  // 不正な 1 バイトの後の結合文字は、不正な 1
  // バイトに含めず、別のクラスタになる
  const std::string bad_then_mark = "\xFF\u0301";
  expect_size(jp_grapheme_count::grapheme_count(bad_then_mark), 2,
              "invalid then combining");
  expect_starts(jp_grapheme_count::grapheme_boundaries(bad_then_mark), {0, 1},
                "invalid then combining boundaries");
}

/*
{
  "責務": { "test_control":
"制御文字（改行など）が単独のクラスタになることを検査する" }, "処理": [
    "a、改行、b の 3 文字が 3 クラスタになることを確かめる",
    "改行の後の結合文字が、改行に含まれず別のクラスタになることを確かめる",
    "CR と LF は、設計どおり別々のクラスタになることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["CR LF の連結（GB3）は対象外のため、2 クラスタになる"]
}
*/
void test_control() {
  expect_size(jp_grapheme_count::grapheme_count("a\nb"), 3, "a newline b");
  expect_starts(jp_grapheme_count::grapheme_boundaries("\n\u0301"), {0, 1},
                "newline then combining boundaries");
  expect_size(jp_grapheme_count::grapheme_count("\r\n"), 2, "cr lf");
}

/*
{
  "責務": { "test_cjk": "日本語の文字（漢字）が 1 文字ずつ数えられることを検査する" }, "処理": [ "「東京都」が 3 クラスタで、開始位置が 0, 3, 6 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["各漢字は 3 バイト"]
}
*/
void test_cjk() {
  const std::string tokyo = "東京都";
  expect_size(jp_grapheme_count::grapheme_count(tokyo), 3, "tokyo metropolis");
  expect_starts(jp_grapheme_count::grapheme_boundaries(tokyo), {0, 3, 6},
                "tokyo boundaries");
}

/*
{
  "責務": { "test_consistency":
"混在した文字列で、書記素数と開始位置の列が整合することを検査する" }, "処理": [
    "ASCII、結合文字、ZWJ、不正なバイトを混ぜた文字列で expect_consistent を実行する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_consistency() {
  const std::string mixed = "東京\u3099 e\u0301\U0001F468\u200D\U0001F469\n\xFF"
                            "z";
  expect_consistent(mixed, "mixed consistent");
}

} // namespace

/*
{
  "責務": { "main": "全ての検査を実行し、結果を標準出力に表示する" },
  "処理": [
    "各 test_ 関数を呼ぶ",
    "検査数と失敗数を表示する",
    "失敗が 1 つでもあれば終了コード 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "失敗が無ければ 0、あれば 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  test_empty();
  test_ascii();
  test_hiragana_combining();
  test_latin_combining();
  test_zwj_emoji();
  test_variation_selector();
  test_invalid_utf8();
  test_control();
  test_cjk();
  test_consistency();

  std::printf("jp_grapheme_count tests: %d checks, %d failures\n", g_checks,
              g_failures);
  return g_failures == 0 ? 0 : 1;
}
