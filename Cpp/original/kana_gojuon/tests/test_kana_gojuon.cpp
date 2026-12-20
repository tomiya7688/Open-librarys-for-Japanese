#include "kana_gojuon.hpp"

#include <cstdio>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

// 全関数が noexcept であることを、コンパイル時に確かめる
static_assert(noexcept(kana_gojuon::row_of(U'あ')), "row_of は noexcept であること");
static_assert(noexcept(kana_gojuon::dan_of(U'あ')), "dan_of は noexcept であること");
static_assert(noexcept(kana_gojuon::is_gojuon(U'あ')), "is_gojuon は noexcept であること");

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を1増やす",
    "条件が偽なら失敗数を増やし、ラベルを標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_true(bool ok, const char* label) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label);
    }
}

/*
{
  "責務": { "expect_row": "文字の行が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "row_of で行を求め、期待値と違えば失敗数を増やす",
    "失敗時は文字のコードポイントと実際の行の番号を標準エラーに表示する"
  ],
  "引数": {
    "c": "検査する文字",
    "expected": "期待する行",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名・コードポイント・実際の行を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_row(char32_t c, kana_gojuon::Row expected, const char* label) {
    ++g_checks;
    const kana_gojuon::Row actual = kana_gojuon::row_of(c);
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (U+%04lX, row: %d, expected: %d)\n", label,
                     static_cast<unsigned long>(c), static_cast<int>(actual),
                     static_cast<int>(expected));
    }
}

/*
{
  "責務": { "expect_dan": "文字の段が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "dan_of で段を求め、期待値と違えば失敗数を増やす",
    "失敗時は文字のコードポイントと実際の段の番号を標準エラーに表示する"
  ],
  "引数": {
    "c": "検査する文字",
    "expected": "期待する段",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名・コードポイント・実際の段を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_dan(char32_t c, kana_gojuon::Dan expected, const char* label) {
    ++g_checks;
    const kana_gojuon::Dan actual = kana_gojuon::dan_of(c);
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (U+%04lX, dan: %d, expected: %d)\n", label,
                     static_cast<unsigned long>(c), static_cast<int>(actual),
                     static_cast<int>(expected));
    }
}

/*
{
  "責務": { "expect_cell": "文字の行と段が両方とも期待どおりかを検査する" },
  "処理": [
    "expect_row で行を検査する",
    "expect_dan で段を検査する"
  ],
  "引数": {
    "c": "検査する文字",
    "row": "期待する行",
    "dan": "期待する段"
  },
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" }
}
*/
void expect_cell(char32_t c, kana_gojuon::Row row, kana_gojuon::Dan dan) {
    expect_row(c, row, "行");
    expect_dan(c, dan, "段");
}

/*
{
  "責務": { "run_tests": "全ての検査を実行し、結果を終了コードの形にまとめる" },
  "処理": [
    "基本の 46 字（ひらがな・カタカナ）を行と段で検査する",
    "ん・っ・ー・漢字などが行なしになることを検査する",
    "小書きの仮名、ゐ・ゑ、濁音・半濁音を検査する",
    "ひらがなの全範囲でカタカナと行・段が一致することを検査する",
    "失敗数に応じて結果を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力・標準エラー": "検査の結果を表示する" }
}
*/
int run_tests() {
    using kana_gojuon::Dan;
    using kana_gojuon::Row;

    // 基本 46 字（あ〜ん）。ゐ・ゑ はこの 46 字に含めないが、別に検査する。
    // 各行は「ひらがな・カタカナ・行・段」の順。
    struct Gojuon {
        char32_t hira;
        char32_t kata;
        Row row;
        Dan dan;
    };
    const Gojuon basic[] = {
        {U'あ', U'ア', Row::A, Dan::A},   {U'い', U'イ', Row::A, Dan::I},
        {U'う', U'ウ', Row::A, Dan::U},   {U'え', U'エ', Row::A, Dan::E},
        {U'お', U'オ', Row::A, Dan::O},
        {U'か', U'カ', Row::Ka, Dan::A},  {U'き', U'キ', Row::Ka, Dan::I},
        {U'く', U'ク', Row::Ka, Dan::U},  {U'け', U'ケ', Row::Ka, Dan::E},
        {U'こ', U'コ', Row::Ka, Dan::O},
        {U'さ', U'サ', Row::Sa, Dan::A},  {U'し', U'シ', Row::Sa, Dan::I},
        {U'す', U'ス', Row::Sa, Dan::U},  {U'せ', U'セ', Row::Sa, Dan::E},
        {U'そ', U'ソ', Row::Sa, Dan::O},
        {U'た', U'タ', Row::Ta, Dan::A},  {U'ち', U'チ', Row::Ta, Dan::I},
        {U'つ', U'ツ', Row::Ta, Dan::U},  {U'て', U'テ', Row::Ta, Dan::E},
        {U'と', U'ト', Row::Ta, Dan::O},
        {U'な', U'ナ', Row::Na, Dan::A},  {U'に', U'ニ', Row::Na, Dan::I},
        {U'ぬ', U'ヌ', Row::Na, Dan::U},  {U'ね', U'ネ', Row::Na, Dan::E},
        {U'の', U'ノ', Row::Na, Dan::O},
        {U'は', U'ハ', Row::Ha, Dan::A},  {U'ひ', U'ヒ', Row::Ha, Dan::I},
        {U'ふ', U'フ', Row::Ha, Dan::U},  {U'へ', U'ヘ', Row::Ha, Dan::E},
        {U'ほ', U'ホ', Row::Ha, Dan::O},
        {U'ま', U'マ', Row::Ma, Dan::A},  {U'み', U'ミ', Row::Ma, Dan::I},
        {U'む', U'ム', Row::Ma, Dan::U},  {U'め', U'メ', Row::Ma, Dan::E},
        {U'も', U'モ', Row::Ma, Dan::O},
        {U'や', U'ヤ', Row::Ya, Dan::A},  {U'ゆ', U'ユ', Row::Ya, Dan::U},
        {U'よ', U'ヨ', Row::Ya, Dan::O},
        {U'ら', U'ラ', Row::Ra, Dan::A},  {U'り', U'リ', Row::Ra, Dan::I},
        {U'る', U'ル', Row::Ra, Dan::U},  {U'れ', U'レ', Row::Ra, Dan::E},
        {U'ろ', U'ロ', Row::Ra, Dan::O},
        {U'わ', U'ワ', Row::Wa, Dan::A},  {U'を', U'ヲ', Row::Wa, Dan::O},
        {U'ん', U'ン', Row::None, Dan::None},
    };

    // 基本 46 字の数を確かめる（表の作り間違いを防ぐ）
    expect_true(sizeof(basic) / sizeof(basic[0]) == 46, "基本の字数は 46 字");

    // あ〜わ の行と段、ん が行なし
    for (const Gojuon& g : basic) {
        expect_cell(g.hira, g.row, g.dan);
    }

    // ひらがなとカタカナで同じ行・段になる（全 46 字）
    for (const Gojuon& g : basic) {
        expect_cell(g.kata, g.row, g.dan);
    }

    // ん・っ・ー・漢字・英数字・記号は行なし
    expect_cell(U'ん', Row::None, Dan::None);
    expect_cell(U'っ', Row::None, Dan::None);
    expect_cell(U'ッ', Row::None, Dan::None);
    expect_cell(U'ー', Row::None, Dan::None);
    expect_cell(U'漢', Row::None, Dan::None);
    expect_cell(U'字', Row::None, Dan::None);
    expect_cell(U'A', Row::None, Dan::None);
    expect_cell(U'1', Row::None, Dan::None);
    expect_cell(U'。', Row::None, Dan::None);
    expect_cell(U' ', Row::None, Dan::None);

    // ゕ・ゖ（カ・ケの小書き）は行なし
    expect_cell(U'ゕ', Row::None, Dan::None);
    expect_cell(U'ゖ', Row::None, Dan::None);
    expect_cell(U'ヵ', Row::None, Dan::None);
    expect_cell(U'ヶ', Row::None, Dan::None);

    // ゔ（ヴ）・くり返し記号・濁点・半濁点は行なし
    expect_cell(U'ゔ', Row::None, Dan::None);
    expect_cell(U'ヴ', Row::None, Dan::None);
    expect_cell(U'ゝ', Row::None, Dan::None);
    expect_cell(U'ゞ', Row::None, Dan::None);
    expect_cell(U'ヽ', Row::None, Dan::None);
    expect_cell(U'ヾ', Row::None, Dan::None);
    expect_cell(U'\u309B', Row::None, Dan::None);  // ゛（濁点）
    expect_cell(U'\u309C', Row::None, Dan::None);  // ゜（半濁点）

    // 小書きの仮名（ぁ・ゃ・ゎ）は基になる仮名の行と段
    expect_cell(U'ぁ', Row::A, Dan::A);
    expect_cell(U'ぃ', Row::A, Dan::I);
    expect_cell(U'ぅ', Row::A, Dan::U);
    expect_cell(U'ぇ', Row::A, Dan::E);
    expect_cell(U'ぉ', Row::A, Dan::O);
    expect_cell(U'ゃ', Row::Ya, Dan::A);
    expect_cell(U'ゅ', Row::Ya, Dan::U);
    expect_cell(U'ょ', Row::Ya, Dan::O);
    expect_cell(U'ゎ', Row::Wa, Dan::A);

    // カタカナの小書きも同じ行と段
    expect_cell(U'ァ', Row::A, Dan::A);
    expect_cell(U'ィ', Row::A, Dan::I);
    expect_cell(U'ゥ', Row::A, Dan::U);
    expect_cell(U'ェ', Row::A, Dan::E);
    expect_cell(U'ォ', Row::A, Dan::O);
    expect_cell(U'ャ', Row::Ya, Dan::A);
    expect_cell(U'ュ', Row::Ya, Dan::U);
    expect_cell(U'ョ', Row::Ya, Dan::O);
    expect_cell(U'ヮ', Row::Wa, Dan::A);

    // ゐ は わ行 い段、ゑ は わ行 え段（カタカナのヰ・ヱも同じ）
    expect_cell(U'ゐ', Row::Wa, Dan::I);
    expect_cell(U'ゑ', Row::Wa, Dan::E);
    expect_cell(U'ヰ', Row::Wa, Dan::I);
    expect_cell(U'ヱ', Row::Wa, Dan::E);

    // 濁音・半濁音は清音と同じ行・段
    expect_cell(U'が', Row::Ka, Dan::A);
    expect_cell(U'ぎ', Row::Ka, Dan::I);
    expect_cell(U'ざ', Row::Sa, Dan::A);
    expect_cell(U'ぢ', Row::Ta, Dan::I);
    expect_cell(U'づ', Row::Ta, Dan::U);
    expect_cell(U'ば', Row::Ha, Dan::A);
    expect_cell(U'ぱ', Row::Ha, Dan::A);
    expect_cell(U'ぽ', Row::Ha, Dan::O);
    expect_cell(U'ガ', Row::Ka, Dan::A);
    expect_cell(U'パ', Row::Ha, Dan::A);
    expect_cell(U'ポ', Row::Ha, Dan::O);

    // 対象範囲の外（ひらがなの前後、カタカナの前後）は行なし
    expect_cell(U'\u3040', Row::None, Dan::None);  // ひらがなの直前
    expect_cell(U'\u3097', Row::None, Dan::None);  // ひらがなの直後
    expect_cell(U'\u30A0', Row::None, Dan::None);  // カタカナの直前
    expect_cell(U'\u30F7', Row::None, Dan::None);  // カタカナの直後（ヷ）

    // is_gojuon は行がある文字だけ true
    expect_true(kana_gojuon::is_gojuon(U'あ'), "is_gojuon: あ は true");
    expect_true(kana_gojuon::is_gojuon(U'ア'), "is_gojuon: ア は true");
    expect_true(kana_gojuon::is_gojuon(U'ぱ'), "is_gojuon: ぱ は true");
    expect_true(kana_gojuon::is_gojuon(U'ゃ'), "is_gojuon: ゃ は true");
    expect_true(!kana_gojuon::is_gojuon(U'ん'), "is_gojuon: ん は false");
    expect_true(!kana_gojuon::is_gojuon(U'っ'), "is_gojuon: っ は false");
    expect_true(!kana_gojuon::is_gojuon(U'漢'), "is_gojuon: 漢 は false");
    expect_true(!kana_gojuon::is_gojuon(U'ー'), "is_gojuon: ー は false");

    // ひらがなの全範囲（U+3041〜U+3096）で、カタカナ（+0x60）と行・段が一致する
    for (char32_t c = U'\u3041'; c <= U'\u3096'; ++c) {
        const char32_t k = static_cast<char32_t>(c + 0x60);
        expect_true(kana_gojuon::row_of(c) == kana_gojuon::row_of(k),
                    "全範囲: ひらがなとカタカナで行が一致する");
        expect_true(kana_gojuon::dan_of(c) == kana_gojuon::dan_of(k),
                    "全範囲: ひらがなとカタカナで段が一致する");
    }

    if (g_failures != 0) {
        std::fprintf(stderr, "kana_gojuon_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("kana_gojuon_test: %d 件すべて OK\n", g_checks);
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
