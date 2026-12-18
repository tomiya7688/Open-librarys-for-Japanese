#include "kana_width.hpp"

#include <cstdio>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_str": "文字列が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "文字列が一致しなければ失敗数を増やし、ラベルと各文字のコードポイントを標準エラーに表示する"
  ],
  "引数": {
    "actual": "実際の文字列",
    "expected": "期待する文字列",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と実際の値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_str(const std::u32string& actual, const std::u32string& expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual:", label);
        for (const char32_t cp : actual) {
            std::fprintf(stderr, " U+%04X", static_cast<unsigned int>(cp));
        }
        std::fprintf(stderr, ")\n");
    }
}

}  // namespace

/*
{
  "責務": { "main": "全角と半角のカタカナ変換を検査し、結果を標準出力に表示する" },
  "処理": [
    "半角→全角の清音・濁音・半濁音・結合できない濁点を検査する",
    "全角→半角の清音・濁音・半濁音を検査する",
    "長音・中点・ひらがな・漢字・英数字が残ることを検査する",
    "清音・濁音・半濁音の往復を検査する",
    "失敗数に応じて終了コードを決める"
  ],
  "引数": {},
  "戻り値": { "int": "全部成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "全件成功時に検査数を表示する", "標準エラー": "失敗した検査を表示する" }
}
*/
int main() {
    namespace kw = kana_width;

    // 半角→全角: 清音は 1 対 1 で変換する
    expect_str(kw::to_fullwidth_kana(U"ｱｲｳｴｵ"), U"アイウエオ", "半角→全角: ア行の清音");
    expect_str(kw::to_fullwidth_kana(U"ｶｷｸｹｺ"), U"カキクケコ", "半角→全角: カ行の清音");
    expect_str(kw::to_fullwidth_kana(U"ｻｼｽｾｿﾀﾁﾂﾃﾄ"), U"サシスセソタチツテト", "半角→全角: サ行・タ行の清音");
    expect_str(kw::to_fullwidth_kana(U"ﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎ"), U"ナニヌネノハヒフヘホ", "半角→全角: ナ行・ハ行の清音");
    expect_str(kw::to_fullwidth_kana(U"ﾏﾐﾑﾒﾓﾔﾕﾖ"), U"マミムメモヤユヨ", "半角→全角: マ行・ヤ行の清音");
    expect_str(kw::to_fullwidth_kana(U"ﾗﾘﾙﾚﾛﾜｦﾝ"), U"ラリルレロワヲン", "半角→全角: ラ行・ワ行・ヲ・ンの清音");
    expect_str(kw::to_fullwidth_kana(U"ｧｨｩｪｫｬｭｮｯ"), U"ァィゥェォャュョッ", "半角→全角: 小書きの清音");

    // 半角→全角: 濁点・半濁点を結合して 1 文字にする
    expect_str(kw::to_fullwidth_kana(U"ｶﾞ"), U"ガ", "半角→全角: ｶﾞ → ガ");
    expect_str(kw::to_fullwidth_kana(U"ｳﾞ"), U"ヴ", "半角→全角: ｳﾞ → ヴ");
    expect_str(kw::to_fullwidth_kana(U"ﾊﾟ"), U"パ", "半角→全角: ﾊﾟ → パ");
    expect_str(kw::to_fullwidth_kana(U"ﾊﾞ"), U"バ", "半角→全角: ﾊﾞ → バ");
    expect_str(kw::to_fullwidth_kana(U"ﾜﾞ"), U"ヷ", "半角→全角: ﾜﾞ → ヷ");
    expect_str(kw::to_fullwidth_kana(U"ｶﾞｷﾞｸﾞｹﾞｺﾞ"), U"ガギグゲゴ", "半角→全角: 濁音の連続");
    expect_str(kw::to_fullwidth_kana(U"ﾊﾟﾋﾟﾌﾟﾍﾟﾎﾟ"), U"パピプペポ", "半角→全角: 半濁音の連続");

    // 半角→全角: 結合できない濁点・半濁点はそのまま残す
    expect_str(kw::to_fullwidth_kana(U"ﾞ"), U"\uFF9E", "半角→全角: 濁点単独は残る");
    expect_str(kw::to_fullwidth_kana(U"ﾟ"), U"\uFF9F", "半角→全角: 半濁点単独は残る");
    expect_str(kw::to_fullwidth_kana(U"ｱﾞ"), U"ア\uFF9E", "半角→全角: 清音の後の濁点は残る");
    expect_str(kw::to_fullwidth_kana(U"ｶﾟ"), U"カ\uFF9F", "半角→全角: 濁音に半濁点は付かず残る");
    expect_str(kw::to_fullwidth_kana(U"ﾞｶ"), U"\uFF9Eカ", "半角→全角: 先頭の濁点は残る");

    // 全角→半角: 清音は 1 対 1 で変換する
    expect_str(kw::to_halfwidth_kana(U"アイウエオ"), U"ｱｲｳｴｵ", "全角→半角: ア行の清音");
    expect_str(kw::to_halfwidth_kana(U"カキクケコサシスセソ"), U"ｶｷｸｹｺｻｼｽｾｿ", "全角→半角: カ行・サ行の清音");
    expect_str(kw::to_halfwidth_kana(U"タチツテトナニヌネノ"), U"ﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉ", "全角→半角: タ行・ナ行の清音");
    expect_str(kw::to_halfwidth_kana(U"ハヒフヘホマミムメモ"), U"ﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓ", "全角→半角: ハ行・マ行の清音");
    expect_str(kw::to_halfwidth_kana(U"ヤユヨラリルレロワヲン"), U"ﾔﾕﾖﾗﾘﾙﾚﾛﾜｦﾝ", "全角→半角: ヤ行・ラ行・ワ行・ヲ・ンの清音");
    expect_str(kw::to_halfwidth_kana(U"ァィゥェォャュョッ"), U"ｧｨｩｪｫｬｭｮｯ", "全角→半角: 小書きの清音");

    // 全角→半角: 濁音・半濁音は基本の字と濁点・半濁点の 2 文字に分ける
    expect_str(kw::to_halfwidth_kana(U"ガ"), U"ｶﾞ", "全角→半角: ガ → ｶﾞ");
    expect_str(kw::to_halfwidth_kana(U"ヴ"), U"ｳﾞ", "全角→半角: ヴ → ｳﾞ");
    expect_str(kw::to_halfwidth_kana(U"パ"), U"ﾊﾟ", "全角→半角: パ → ﾊﾟ");
    expect_str(kw::to_halfwidth_kana(U"ヷ"), U"ﾜﾞ", "全角→半角: ヷ → ﾜﾞ");
    expect_str(kw::to_halfwidth_kana(U"ダヂヅデドバビブベボ"), U"ﾀﾞﾁﾞﾂﾞﾃﾞﾄﾞﾊﾞﾋﾞﾌﾞﾍﾞﾎﾞ", "全角→半角: 濁音の連続");
    expect_str(kw::to_halfwidth_kana(U"パピプペポ"), U"ﾊﾟﾋﾟﾌﾟﾍﾟﾎﾟ", "全角→半角: 半濁音の連続");

    // 長音・中点は両方向で変換せず残す
    expect_str(kw::to_fullwidth_kana(U"ー・"), U"ー・", "半角→全角: 全角の長音と中点は残る");
    expect_str(kw::to_halfwidth_kana(U"ー・"), U"ー・", "全角→半角: 長音と中点は残る");

    // ひらがな・漢字・英数字は残す
    expect_str(kw::to_fullwidth_kana(U"あいう漢字ABC123"), U"あいう漢字ABC123", "半角→全角: ひらがな・漢字・英数字は残る");
    expect_str(kw::to_halfwidth_kana(U"あいう漢字ABC123"), U"あいう漢字ABC123", "全角→半角: ひらがな・漢字・英数字は残る");

    // 混在する文字列
    expect_str(kw::to_fullwidth_kana(U"ｶﾞｯｺｰ ABC"), U"ガッコー ABC", "半角→全角: 混在する文字列");
    expect_str(kw::to_halfwidth_kana(U"ガッコー・漢字"), U"ｶﾞｯｺー・漢字", "全角→半角: 混在する文字列（長音・中点は残る）");

    // 空文字列は空のまま
    expect_str(kw::to_fullwidth_kana(U""), U"", "半角→全角: 空文字列");
    expect_str(kw::to_halfwidth_kana(U""), U"", "全角→半角: 空文字列");

    // 清音の往復（半角→全角→半角）: 長音 U+FF70 を除く半角カタカナ
    for (char32_t cp = 0xFF66; cp <= 0xFF9D; ++cp) {
        if (cp == 0xFF70) {
            continue;
        }
        const std::u32string original(1, cp);
        expect_str(kw::to_halfwidth_kana(kw::to_fullwidth_kana(original)), original,
                   "往復（半角→全角→半角）: 半角カタカナの清音");
    }

    // 濁音・半濁音の往復（全角→半角→全角）: 全角カタカナ（長音・中点を除く）
    for (char32_t cp = 0x30A1; cp <= 0x30FA; ++cp) {
        const std::u32string original(1, cp);
        expect_str(kw::to_fullwidth_kana(kw::to_halfwidth_kana(original)), original,
                   "往復（全角→半角→全角）: 全角カタカナ");
    }

    // 往復の確認（濁音・半濁音の文字列全体）
    const std::u32string voiced = U"ガギグゲゴヴパピプペポ";
    expect_str(kw::to_fullwidth_kana(kw::to_halfwidth_kana(voiced)), voiced,
               "往復: 濁音・半濁音の文字列");

    if (g_failures != 0) {
        std::fprintf(stderr, "kana_width_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("kana_width_test: %d 件すべて OK\n", g_checks);
    return 0;
}
