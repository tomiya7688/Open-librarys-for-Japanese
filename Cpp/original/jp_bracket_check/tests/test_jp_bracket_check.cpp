#include "jp_bracket_check.hpp"

#include <cstdio>
#include <string>
#include <string_view>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_bool": "bool の値が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに検査名を表示する"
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
  }
}
*/
void expect_bool(bool actual, bool expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: %s, expected: %s)\n", label,
                     actual ? "true" : "false", expected ? "true" : "false");
    }
}

/*
{
  "責務": { "expect_size": "std::size_t の値が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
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
  }
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: %zu, expected: %zu)\n", label, actual, expected);
    }
}

/*
{
  "責務": { "run_tests": "括弧の対応・先頭の不正位置・不正な UTF-8 の検査をまとめて実行する" },
  "処理": [
    "is_balanced の正しい例と不正な例を検査する",
    "first_unbalanced_offset が最初の不正な位置を返すことを検査する",
    "括弧のない文字列と空文字を検査する",
    "不正な UTF-8 を含んでも例外や範囲外の読み出しが無いことを検査する"
  ],
  "引数": {},
  "戻り値": { "int": "失敗が無ければ 0、あれば 1" },
  "副作用": { "標準出力": "成功時に検査数を表示する", "標準エラー": "失敗時に検査名を表示する" },
  "補足": [
    "期待値は、バイト位置を手で数えて確かめた値だけを使う",
    "全角の括弧と「あ」は UTF-8 で 3 バイトなので、位置は 3 の倍数になる"
  ]
}
*/
int run_tests() {
    namespace jb = jp_bracket_check;
    const std::size_t npos = std::string_view::npos;

    // 正しく対応する例と、対応しない例（丸括弧）
    // （あ）: （0・あ3・）6
    expect_bool(jb::is_balanced("（あ）"), true, "is_balanced: （あ） は正しい");
    // （あ: （0 が閉じていない
    expect_bool(jb::is_balanced("（あ"), false, "is_balanced: （あ は不正（閉じていない）");
    expect_size(jb::first_unbalanced_offset("（あ"), 0, "offset: （あ は 0（閉じていない開き括弧）");
    expect_size(jb::first_unbalanced_offset("（あ）"), npos, "offset: （あ） は npos");

    // 組の種類（鉤括弧・二重鉤括弧）
    // 『あ』: 『0・あ3・』6
    expect_bool(jb::is_balanced("『あ』"), true, "is_balanced: 『あ』 は正しい");
    // 「あ『: 「0・あ3・『6 が閉じていない。最も内側の 『 の位置 6 を返す
    expect_bool(jb::is_balanced("「あ『"), false, "is_balanced: 「あ『 は不正");
    expect_size(jb::first_unbalanced_offset("「あ『"), 6, "offset: 「あ『 は 6（最も内側の未了）");
    // 「あ』: 「0・あ3・』6 は組が違う。閉じ括弧の位置 6 を返す
    expect_bool(jb::is_balanced("「あ』"), false, "is_balanced: 「あ』 は組が違うので不正");
    expect_size(jb::first_unbalanced_offset("「あ』"), 6, "offset: 「あ』 は 6（組が違う閉じ括弧）");

    // 閉じ括弧だけ
    // ）: ）0 は対応する開き括弧が無い
    expect_bool(jb::is_balanced("）"), false, "is_balanced: ） だけは不正");
    expect_size(jb::first_unbalanced_offset("）"), 0, "offset: ） は 0");
    // あ）: あ0〜2・）3
    expect_size(jb::first_unbalanced_offset("あ）"), 3, "offset: あ） は 3");
    // 「あ」）: 「0・あ3・」6・）9。対応しない ） の位置 9
    expect_bool(jb::is_balanced("「あ」）"), false, "is_balanced: 「あ」） は不正");
    expect_size(jb::first_unbalanced_offset("「あ」）"), 9, "offset: 「あ」） は 9");

    // 閉じていない開き括弧が複数ある時は、最も内側（末尾に近い方）の位置
    // （「あ: （0・「3・あ6。残った最も内側の 「 の位置 3
    expect_size(jb::first_unbalanced_offset("（「あ"), 3, "offset: （「あ は 3（最も内側）");

    // 正しい入れ子
    // （「あ」）: （0・「3・あ6・」9・）12
    expect_bool(jb::is_balanced("（「あ」）"), true, "is_balanced: （「あ」） は正しい");
    // （「あ）」: （0・「3・あ6・）9 は 「 と組が違う。位置 9 を返す
    expect_bool(jb::is_balanced("（「あ）」"), false, "is_balanced: （「あ）」 は入れ子が不正");
    expect_size(jb::first_unbalanced_offset("（「あ）」"), 9, "offset: （「あ）」 は 9");

    // 続けて並ぶ正しい例（6 組すべて）
    expect_bool(jb::is_balanced("（あ）「い」『う』［え］〔お〕【か】"), true,
                "is_balanced: 6 組すべてが続けて並ぶ例は正しい");
    // 組の対応が違う例（〔 を ］ で閉じる）
    // 〔0・あ3・］6
    expect_bool(jb::is_balanced("〔あ］"), false, "is_balanced: 〔あ］ は組が違うので不正");
    expect_size(jb::first_unbalanced_offset("〔あ］"), 6, "offset: 〔あ］ は 6");
    // 【】 の組の検査（正しい）
    expect_bool(jb::is_balanced("【】"), true, "is_balanced: 【】 は正しい");

    // 括弧のない文字列と空文字
    expect_bool(jb::is_balanced(""), true, "is_balanced: 空文字は正しい");
    expect_size(jb::first_unbalanced_offset(""), npos, "offset: 空文字は npos");
    expect_bool(jb::is_balanced("あいう"), true, "is_balanced: 括弧のない文字列は正しい");
    expect_size(jb::first_unbalanced_offset("あいう"), npos, "offset: 括弧のない文字列は npos");
    // ASCII の括弧は対象外（対応していなくても検査しない）
    expect_bool(jb::is_balanced("(abc)"), true, "is_balanced: ASCII の丸括弧は対象外");
    expect_bool(jb::is_balanced("abc)"), true, "is_balanced: ASCII の閉じ括弧だけは対象外");
    expect_size(jb::first_unbalanced_offset("abc)"), npos, "offset: ASCII の閉じ括弧は npos");

    // 不正な UTF-8（括弧として扱わず、範囲外を読まないこと）
    // 先頭の 0xFF は 1 バイト飛ばし、（ は 1 バイト目
    expect_bool(jb::is_balanced(std::string("\xFF") + "（あ）"), true,
                "invalid UTF-8: 先頭の不正バイトを飛ばして正しく判定する");
    // （ の後に途中で切れた 3 バイト列（末尾）。（ は閉じていない
    expect_bool(jb::is_balanced(std::string("（") + "\xE3"), false,
                "invalid UTF-8: 末尾で切れた列を含むと（ は閉じていない");
    expect_size(jb::first_unbalanced_offset(std::string("（") + "\xE3"), 0,
                "invalid UTF-8: 末尾で切れた列の前の（ は 0");
    // 続きバイトだけ（0x80）の後の ）: ）は 1 バイト目で対応する開き括弧が無い
    expect_size(jb::first_unbalanced_offset(std::string("\x80") + "）"), 1,
                "invalid UTF-8: 続きバイトだけの後の ） は 1");
    // EF BC の後に（（EF BC 88）。最初の EF は続きが足りず不正、（ は 2 バイト目
    expect_size(jb::first_unbalanced_offset(std::string("\xEF\xBC") + "（"), 2,
                "invalid UTF-8: 途中で切れた列の後の（ は 2");
    // 途中で切れた 3 バイト列だけ（範囲外を読まない）
    expect_bool(jb::is_balanced(std::string("\xE3\x81")), true,
                "invalid UTF-8: 途中で切れた列だけは括弧なしで正しい");
    // サロゲート（U+D800）、過長表現（C0 AF）、U+10FFFF を超える列はすべて不正
    expect_bool(jb::is_balanced(std::string("\xED\xA0\x80")), true,
                "invalid UTF-8: サロゲートの列は括弧として扱わない");
    expect_bool(jb::is_balanced(std::string("\xC0\xAF")), true,
                "invalid UTF-8: 過長表現の列は括弧として扱わない");
    expect_bool(jb::is_balanced(std::string("\xF4\x90\x80\x80")), true,
                "invalid UTF-8: U+10FFFF を超える列は括弧として扱わない");
    // 4 バイトの正しい文字（絵文字）は括弧ではない
    expect_bool(jb::is_balanced("\xF0\x9F\x98\x80"), true,
                "UTF-8: 4 バイトの文字は括弧ではない");

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_bracket_check_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_bracket_check_test: %d 件すべて OK\n", g_checks);
    return 0;
}

}  // namespace

/*
{
  "責務": { "main": "テストを実行し、結果を終了コードで返す" },
  "処理": ["run_tests を呼ぶ"],
  "引数": {},
  "戻り値": { "int": "run_tests の結果（成功 0、失敗 1）" },
  "副作用": { "標準出力・標準エラー": "run_tests の表示を行う" }
}
*/
int main() {
    return run_tests();
}
