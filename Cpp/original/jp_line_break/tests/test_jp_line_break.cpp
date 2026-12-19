#include "jp_line_break.hpp"

#include <cstdio>
#include <string>
#include <vector>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_true": "判定結果が true であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "値が false なら失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "actual": "判定した結果",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_true(bool actual, const char* label) {
    ++g_checks;
    if (!actual) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: false, expected: true)\n", label);
    }
}

/*
{
  "責務": { "expect_false": "判定結果が false であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "値が true なら失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "actual": "判定した結果",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_false(bool actual, const char* label) {
    ++g_checks;
    if (actual) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: true, expected: false)\n", label);
    }
}

/*
{
  "責務": { "expect_points": "折り返し位置の一覧が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "一覧の要素数と各添字が一致しなければ失敗数を増やし、標準エラーに実際の値を表示する"
  ],
  "引数": {
    "actual": "find_break_points が返した添字の一覧",
    "expected": "期待する添字の一覧（昇順）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と実際の添字を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_points(const std::vector<std::size_t>& actual,
                   const std::vector<std::size_t>& expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual:", label);
        for (const std::size_t p : actual) {
            std::fprintf(stderr, " %zu", p);
        }
        std::fprintf(stderr, ")\n");
    }
}

}  // namespace

/*
{
  "責務": { "main": "折り返し判定と折り返し位置の一覧を検査し、結果を標準出力に表示する" },
  "処理": [
    "行頭禁止の文字が行頭に置けないことを検査する",
    "行末禁止の文字の後で折り返せないことを検査する",
    "通常の文字の間で折り返せることを検査する",
    "半角の英数字どうしの間で折り返せないことを検査する",
    "find_break_points の位置が can_break_between と一致することを検査する",
    "失敗数に応じて終了コードを決める"
  ],
  "引数": {},
  "戻り値": { "int": "全部成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "全件成功時に検査数を表示する", "標準エラー": "失敗した検査を表示する" }
}
*/
int main() {
    namespace jl = jp_line_break;

    // 行頭禁止: 句読点・閉じ括弧・中点・長音は次の文字として置けない
    expect_false(jl::can_break_before(U'。'), "行頭禁止: 句点");
    expect_false(jl::can_break_before(U'、'), "行頭禁止: 読点");
    expect_false(jl::can_break_before(U'」'), "行頭禁止: 閉じ鉤括弧");
    expect_false(jl::can_break_before(U'』'), "行頭禁止: 閉じ二重鉤括弧");
    expect_false(jl::can_break_before(U'〕'), "行頭禁止: 閉じ亀甲括弧");
    expect_false(jl::can_break_before(U'〉'), "行頭禁止: 閉じ山括弧");
    expect_false(jl::can_break_before(U'》'), "行頭禁止: 閉じ二重山括弧");
    expect_false(jl::can_break_before(U'】'), "行頭禁止: 閉じ隅付き括弧");
    expect_false(jl::can_break_before(U'・'), "行頭禁止: 中点");
    expect_false(jl::can_break_before(U'ー'), "行頭禁止: 長音");

    // 行頭禁止: 全角の閉じ括弧類（U+FF09 など）
    expect_false(jl::can_break_before(U'\uFF09'), "行頭禁止: 全角の閉じ丸括弧 U+FF09");
    expect_false(jl::can_break_before(U'\uFF3D'), "行頭禁止: 全角の閉じ角括弧 U+FF3D");
    expect_false(jl::can_break_before(U'\uFF5D'), "行頭禁止: 全角の閉じ波括弧 U+FF5D");

    // 行頭禁止: 小書きのかな・感嘆符・疑問符
    expect_false(jl::can_break_before(U'ぁ'), "行頭禁止: 小書きのひらがな ぁ");
    expect_false(jl::can_break_before(U'っ'), "行頭禁止: 小書きのひらがな っ");
    expect_false(jl::can_break_before(U'ゃ'), "行頭禁止: 小書きのひらがな ゃ");
    expect_false(jl::can_break_before(U'ゎ'), "行頭禁止: 小書きのひらがな ゎ");
    expect_false(jl::can_break_before(U'ァ'), "行頭禁止: 小書きのカタカナ ァ");
    expect_false(jl::can_break_before(U'ッ'), "行頭禁止: 小書きのカタカナ ッ");
    expect_false(jl::can_break_before(U'ョ'), "行頭禁止: 小書きのカタカナ ョ");
    expect_false(jl::can_break_before(U'ヮ'), "行頭禁止: 小書きのカタカナ ヮ");
    expect_false(jl::can_break_before(U'！'), "行頭禁止: 全角の感嘆符");
    expect_false(jl::can_break_before(U'？'), "行頭禁止: 全角の疑問符");

    // 行末禁止: 開き括弧の後では折り返さない
    expect_false(jl::can_break_after(U'「'), "行末禁止: 開き鉤括弧");
    expect_false(jl::can_break_after(U'『'), "行末禁止: 開き二重鉤括弧");
    expect_false(jl::can_break_after(U'〈'), "行末禁止: 開き山括弧");
    expect_false(jl::can_break_after(U'《'), "行末禁止: 開き二重山括弧");
    expect_false(jl::can_break_after(U'【'), "行末禁止: 開き隅付き括弧");
    expect_false(jl::can_break_after(U'〔'), "行末禁止: 開き亀甲括弧");
    expect_false(jl::can_break_after(U'\uFF08'), "行末禁止: 全角の開き丸括弧 U+FF08");
    expect_false(jl::can_break_after(U'\uFF3B'), "行末禁止: 全角の開き角括弧 U+FF3B");
    expect_false(jl::can_break_after(U'\uFF5B'), "行末禁止: 全角の開き波括弧 U+FF5B");

    // 行末禁止の文字は、行頭禁止ではないので行頭に置いてよい
    expect_true(jl::can_break_before(U'「'), "行末禁止の文字は行頭に置ける: 「");
    expect_true(jl::can_break_after(U'。'), "行頭禁止の文字は行末に置ける: 。");

    // 通常の文字の間は折り返してよい
    expect_true(jl::can_break_between(U'あ', U'い'), "通常: ひらがなの間");
    expect_true(jl::can_break_between(U'漢', U'字'), "通常: 漢字の間");
    expect_true(jl::can_break_between(U'ア', U'イ'), "通常: カタカナの間");
    expect_true(jl::can_break_between(U'。', U'あ'), "通常: 句点の後にかな");
    expect_true(jl::can_break_between(U'あ', U'「'), "通常: かなの後に開き鉤括弧");
    expect_true(jl::can_break_between(U'字', U'漢'), "通常: 漢字の後に漢字");

    // 禁則: 次の文字が行頭禁止なら折り返さない
    expect_false(jl::can_break_between(U'あ', U'。'), "禁則: かなの後に句点");
    expect_false(jl::can_break_between(U'漢', U'」'), "禁則: 漢字の後に閉じ鉤括弧");
    expect_false(jl::can_break_between(U'あ', U'ぁ'), "禁則: かなの後に小書きのかな");
    expect_false(jl::can_break_between(U'ア', U'ー'), "禁則: カタカナの後に長音");

    // 禁則: 直前の文字が行末禁止なら折り返さない
    expect_false(jl::can_break_between(U'「', U'あ'), "禁則: 開き鉤括弧の後");
    expect_false(jl::can_break_between(U'（', U'漢'), "禁則: 全角の開き丸括弧の後");

    // 半角の英数字どうしは折り返さない
    expect_false(jl::can_break_between(U'a', U'b'), "英数字: 英小文字の間");
    expect_false(jl::can_break_between(U'A', U'1'), "英数字: 英大文字と数字の間");
    expect_false(jl::can_break_between(U'9', U'0'), "英数字: 数字の間");
    // 英数字と日本語の間は折り返してよい
    expect_true(jl::can_break_between(U'a', U'あ'), "英数字と日本語: 英字の後にかな");
    expect_true(jl::can_break_between(U'あ', U'1'), "英数字と日本語: かなの後に数字");

    // find_break_points: 通常の文字だけの列は、すべての内側の添字が折り返し位置になる
    expect_points(jl::find_break_points(U"あいう"), {1, 2}, "find_break_points: 通常の文字");

    // find_break_points: 句点の前、開き括弧の後、閉じ括弧の前は除外される
    // 添字: あ(0) 。(1) い(2) 「(3) う(4) 」(5) え(6)
    // 「 は行頭に置けるので添字 3 は折り返し位置になる
    expect_points(jl::find_break_points(U"あ。い「う」え"), {2, 3, 6},
                  "find_break_points: 行頭禁止・行末禁止");

    // find_break_points: 半角の英数字どうしの間は除外される
    // 添字: a(0) b(1) c(2) あ(3) 1(4) 2(5)
    // 添字 3（c と あ）と 4（あ と 1）だけが折り返し位置になる
    expect_points(jl::find_break_points(U"abcあ12"), {3, 4}, "find_break_points: 英数字");

    // find_break_points: 空の文字列と 1 文字の文字列は空の一覧
    expect_points(jl::find_break_points(U""), {}, "find_break_points: 空の文字列");
    expect_points(jl::find_break_points(U"あ"), {}, "find_break_points: 1 文字");

    // find_break_points の各位置は can_break_between と一致する
    const std::u32string sample = U"「日本語」の、テスト！ abc123 ー・ｱｲｳ（ぁ）end。";
    std::vector<std::size_t> expected_points;
    for (std::size_t i = 1; i < sample.size(); ++i) {
        if (jl::can_break_between(sample[i - 1], sample[i])) {
            expected_points.push_back(i);
        }
    }
    expect_points(jl::find_break_points(sample), expected_points,
                  "find_break_points と can_break_between の一致");

    // 一覧の各添字は 0 より大きく、長さより小さい
    bool in_range = true;
    for (const std::size_t p : jl::find_break_points(sample)) {
        if (p == 0 || p >= sample.size()) {
            in_range = false;
        }
    }
    expect_true(in_range, "find_break_points: 添字は 0 より大きく長さより小さい");

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_line_break_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_line_break_test: %d 件すべて OK\n", g_checks);
    return 0;
}
