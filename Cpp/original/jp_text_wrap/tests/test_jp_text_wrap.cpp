#include "jp_text_wrap.hpp"

#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_int": "整数の値が期待どおりかを検査する" },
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
void expect_int(int actual, int expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: %d, expected: %d)\n", label, actual, expected);
    }
}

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
  "責務": { "expect_points": "折り返し位置の一覧が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "一覧の要素数と各添字が一致しなければ失敗数を増やし、標準エラーに実際の値を表示する"
  ],
  "引数": {
    "actual": "wrap_positions が返した添字の一覧",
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

/*
{
  "責務": { "lines_fit": "折り返した各行が幅の制限を守っているかを検査する" },
  "処理": [
    "折り返し位置で文字列を行に分ける",
    "各行の表示幅が width 以下か、1 文字だけの行であることを確かめる",
    "どの行も幅 0 の文字で始まらないことを確かめる"
  ],
  "引数": {
    "text": "折り返した文字列",
    "points": "wrap_positions が返した折り返し位置",
    "width": "許容する表示幅"
  },
  "戻り値": { "ok": "すべての行が条件を満たせば true、それ以外は false" },
  "エラー": {},
  "補足": ["検査用の補助関数で、例外は投げない"]
}
*/
bool lines_fit(const std::u32string& text, const std::vector<std::size_t>& points,
               std::size_t width) {
    // 行の開始位置（0 から各折り返し位置まで）
    std::vector<std::size_t> starts;
    starts.push_back(0);
    for (const std::size_t p : points) {
        starts.push_back(p);
    }
    starts.push_back(text.size());
    for (std::size_t i = 0; i + 1 < starts.size(); ++i) {
        const std::size_t from = starts[i];
        const std::size_t to = starts[i + 1];
        // 行の表示幅を合計する
        const std::u32string line = text.substr(from, to - from);
        const std::size_t total = static_cast<std::size_t>(jp_text_wrap::display_width(line));
        // 1 文字だけの行は幅を超えてもよい（無限ループを避けるための規則）
        if (total > width && line.size() != 1) {
            return false;
        }
        // 行の先頭が幅 0 の文字なら直前と分かれているので失敗
        if (!line.empty() && jp_text_wrap::display_width(line[0]) == 0) {
            return false;
        }
    }
    return true;
}

}  // namespace

/*
{
  "責務": { "main": "表示幅・折り返し・行頭禁止・結合文字・例外の挙動を検査し、結果を標準出力に表示する" },
  "処理": [
    "半角・全角・混在の表示幅を検査する",
    "制御文字・結合文字・半角カナの表示幅を検査する",
    "幅 4 で「あいう」が「あい」「う」に分かれることを検査する",
    "行頭禁止の文字の扱いを検査する",
    "結合文字が直前の文字と同じ行に残ることを検査する",
    "空文字列と幅 0 の例外を検査する",
    "失敗数に応じて終了コードを決める"
  ],
  "引数": {},
  "戻り値": { "int": "全部成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "全件成功時に検査数を表示する", "標準エラー": "失敗した検査を表示する" }
}
*/
int main() {
    namespace jtw = jp_text_wrap;

    // 半角のみ・全角のみ・混在の表示幅
    expect_int(jtw::display_width(U"ABC"), 3, "表示幅: 半角 ABC");
    expect_int(jtw::display_width(U"あ"), 2, "表示幅: 全角 あ");
    expect_int(jtw::display_width(U"Aあ"), 3, "表示幅: 混在 Aあ");
    expect_int(jtw::display_width(U""), 0, "表示幅: 空文字列");

    // 文字ごとの表示幅（ASCII・半角カナ・全角・CJK）
    expect_int(jtw::display_width(U' '), 1, "文字の表示幅: 空白は 1");
    expect_int(jtw::display_width(U'~'), 1, "文字の表示幅: U+007E は 1");
    expect_int(jtw::display_width(U'ｱ'), 1, "文字の表示幅: 半角カナ U+FF71 は 1");
    expect_int(jtw::display_width(U'\uFF9F'), 1, "文字の表示幅: 半角記号 U+FF9F は 1");
    expect_int(jtw::display_width(U'漢'), 2, "文字の表示幅: CJK は 2");
    expect_int(jtw::display_width(U'、'), 2, "文字の表示幅: 全角の読点は 2");
    expect_int(jtw::display_width(U'\uFF21'), 2, "文字の表示幅: 全角の英字 U+FF21 は 2");

    // 制御文字は幅 0
    expect_int(jtw::display_width(U'\u0000'), 0, "制御文字: U+0000 は 0");
    expect_int(jtw::display_width(U'\t'), 0, "制御文字: タブは 0");
    expect_int(jtw::display_width(U'\u001F'), 0, "制御文字: U+001F は 0");
    expect_int(jtw::display_width(U'\u007F'), 0, "制御文字: U+007F は 0");

    // 結合文字は幅 0
    expect_int(jtw::display_width(U'\u0301'), 0, "結合文字: U+0301 は 0");
    expect_int(jtw::display_width(U'\u3099'), 0, "結合文字: 結合濁点 U+3099 は 0");
    expect_int(jtw::display_width(U'\u309A'), 0, "結合文字: 結合半濁点 U+309A は 0");
    expect_int(jtw::display_width(U"あ\u3099"), 2, "結合文字: か行の濁点を付けても全角 1 つ分");

    // 幅 4 で「あいう」が「あい」「う」に分かれる
    expect_points(jtw::wrap_positions(U"あいう", 4), {2}, "折り返し: あいう を幅 4 で");

    // 幅 2 なら 1 文字ずつ分かれる
    expect_points(jtw::wrap_positions(U"あいう", 2), {1, 2}, "折り返し: あいう を幅 2 で");

    // 半角は幅どおりに分かれる
    expect_points(jtw::wrap_positions(U"ABCDE", 2), {2, 4}, "折り返し: ABCDE を幅 2 で");

    // 幅に収まる文字列は折り返さない
    expect_points(jtw::wrap_positions(U"ABC", 3), {}, "折り返し: ABC は幅 3 に収まる");
    expect_points(jtw::wrap_positions(U"あい。", 6), {}, "折り返し: あい。 は幅 6 に収まる");

    // 幅が足りない 1 文字は、その文字だけで 1 行にする
    expect_points(jtw::wrap_positions(U"あい", 1), {1}, "折り返し: 幅 1 に全角 2 文字");
    expect_true(lines_fit(U"あいう", jtw::wrap_positions(U"あいう", 1), 1),
                "折り返し: 幅 1 の各行が規則を守る");

    // 半角カナは幅 1 として扱う
    expect_points(jtw::wrap_positions(U"ｱｲｳｴ", 2), {2}, "折り返し: 半角カナ 4 文字を幅 2 で");

    // 行頭禁止: 次の行の先頭に来る場合でも、幅の制限を優先して前倒ししない
    expect_points(jtw::wrap_positions(U"あいう。", 4), {2}, "行頭禁止: あいう。 は幅 4 で「う。」");
    expect_points(jtw::wrap_positions(U"あい。", 4), {2},
                  "行頭禁止: あい。 は幅 4 を守るため「。」が行頭に来る（既知の挙動）");

    // 行頭禁止の文字は行頭に来ない（幅に収まる場合は含めて折り返さない）
    expect_points(jtw::wrap_positions(U"あいう。え", 8), {4}, "行頭禁止: 。は前の行の末尾に残る");

    // 結合文字は直前の文字と同じ行に残る（直前の文字の後ろで分けない）
    expect_points(jtw::wrap_positions(U"あ\u3099い", 2), {2}, "結合文字: あ+濁点 は同じ行に残る");
    expect_points(jtw::wrap_positions(U"あ\u0301い", 1), {2}, "結合文字: 幅 1 でも直前と同じ行に残る");
    expect_true(lines_fit(U"あ\u3099い", jtw::wrap_positions(U"あ\u3099い", 2), 2),
                "結合文字: 行の先頭が幅 0 の文字にならない");

    // 空文字列は折り返し位置の一覧が空
    expect_points(jtw::wrap_positions(U"", 4), {}, "空文字列: 折り返し位置は空");

    // 幅 0 は std::invalid_argument
    bool threw = false;
    try {
        jtw::wrap_positions(U"あいう", 0);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    expect_true(threw, "例外: 幅 0 は std::invalid_argument");

    // 混在文字列の各行が幅の制限を守る
    const std::u32string sample = U"日本語のテキストABCdef、ｱｲｳ。おわり";
    for (std::size_t w = 1; w <= 10; ++w) {
        expect_true(lines_fit(sample, jtw::wrap_positions(sample, w), w),
                    "混在: 各行が幅の制限を守る");
    }

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_text_wrap_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_text_wrap_test: %d 件すべて OK\n", g_checks);
    return 0;
}
