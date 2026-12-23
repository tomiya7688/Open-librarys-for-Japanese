#include <cstddef>
#include <cstdio>
#include <limits>
#include <string>
#include <string_view>
#include <vector>

#include "jp_edit_distance.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_size": "距離の値が期待どおりかを検査する" },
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
  },
  "エラー": {},
  "補足": []
}
*/
void expect_size(std::size_t actual, std::size_t expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s: actual=%zu expected=%zu\n", label, actual, expected);
    }
}

/*
{
  "責務": { "test_empty": "空文字列同士の距離が 0 になり、空との距離が相手の文字数になることを検査する" },
  "処理": [
    "空文字列同士の距離が 0 であることを確かめる",
    "空文字列と「abc」の距離が 3 であることを確かめる",
    "空文字列と「東京」の距離が 2 であることを確かめる（文字数で数える）"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_empty() {
    expect_size(jp_edit_distance::levenshtein("", ""), 0, "empty and empty is 0");
    expect_size(jp_edit_distance::levenshtein("", "abc"), 3, "empty and abc is 3");
    expect_size(jp_edit_distance::levenshtein("東京", ""), 2, "tokyo and empty is 2");
}

/*
{
  "責務": { "test_kanji_kana_substitution": "日本語の代表的な組み合わせで、距離が期待どおりになることを検査する" },
  "処理": [
    "「猫」と「犬」の距離が 1 であることを確かめる",
    "「東京」と「東京都」の距離が 1 であることを確かめる（コードポイント単位）",
    "「ゆうびん」と「ゆーびん」の距離が 1 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_kanji_kana_substitution() {
    expect_size(jp_edit_distance::levenshtein("猫", "犬"), 1, "neko and inu is 1");
    expect_size(jp_edit_distance::levenshtein("東京", "東京都"), 1, "tokyo and tokyo-to is 1");
    expect_size(jp_edit_distance::levenshtein("ゆうびん", "ゆーびん"), 1, "yubin and yu-bin is 1");
}

/*
{
  "責務": { "test_codepoint_unit": "距離がバイト数ではなくコードポイント数で数えられることを検査する" },
  "処理": [
    "「e」と結合アキュート（U+0301）の組（2 コードポイント）と、U+00E9 の「é」（1 コードポイント）の距離が 2 であることを確かめる（正規化しないので、置換 1 と削除 1）",
    "4 バイトの絵文字 U+1F600 と空文字の距離が 1 であることを確かめる",
    "同じ文字の長い列の距離が 0 になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_codepoint_unit() {
    expect_size(jp_edit_distance::levenshtein("e\xCC\x81", "\xC3\xA9"), 2, "combining e (2 cps) and precomposed e (1 cp) is 2");
    expect_size(jp_edit_distance::levenshtein("\xF0\x9F\x98\x80", ""), 1, "emoji and empty is 1");
    expect_size(jp_edit_distance::levenshtein("日本語日本語", "日本語日本語"), 0, "same long text is 0");
}

/*
{
  "責務": { "test_symmetry": "levenshtein(a, b) と levenshtein(b, a) が同じ値になることを検査する" },
  "処理": [
    "いくつかの組み合わせで、順序を入れ替えた距離が一致することを確かめる",
    "長さが違う組み合わせ（長い方と短い方が入れ替わる場合）も確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_symmetry() {
    const std::string_view pairs[][2] = {
        {"猫", "犬"},
        {"東京", "東京都"},
        {"ゆうびん", "ゆーびん"},
        {"kitten", "sitting"},
        {"", "日本語"},
        {"abcdef", "uvw"},
    };
    for (const auto& p : pairs) {
        expect_size(jp_edit_distance::levenshtein(p[0], p[1]),
                    jp_edit_distance::levenshtein(p[1], p[0]),
                    "levenshtein is symmetric");
    }
}

/*
{
  "責務": { "test_known_values": "英語の定番例と日本語の例で、距離の値を検査する" },
  "処理": [
    "kitten と sitting の距離が 3 であることを確かめる",
    "flaw と lawn の距離が 2 であることを確かめる",
    "「日本語」と「日本」の距離が 1 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_known_values() {
    expect_size(jp_edit_distance::levenshtein("kitten", "sitting"), 3, "kitten and sitting is 3");
    expect_size(jp_edit_distance::levenshtein("flaw", "lawn"), 2, "flaw and lawn is 2");
    expect_size(jp_edit_distance::levenshtein("日本語", "日本"), 1, "nihongo and nihon is 1");
}

/*
{
  "責務": { "test_invalid_utf8": "不正な UTF-8 が例外なく、1 バイトずつ 1 文字として数えられることを検査する" },
  "処理": [
    "同じ不正バイトどうしは一致し、距離が 0 になることを確かめる",
    "不正バイト 1 つと ASCII 1 文字の距離が 1 であることを確かめる",
    "途中で切れた 3 バイト文字（「あ」の先頭 2 バイト）と「あ」の距離が 2 であることを確かめる",
    "過剰な長さの符号化（C0 80）は 2 文字として数えられることを確かめる",
    "サロゲート（ED A0 80）は 3 文字として数えられることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
void test_invalid_utf8() {
    expect_size(jp_edit_distance::levenshtein("\xFF\xFE", "\xFF\xFE"), 0, "same invalid bytes is 0");
    expect_size(jp_edit_distance::levenshtein("\xFF", "a"), 1, "invalid byte and ascii is 1");
    expect_size(jp_edit_distance::levenshtein("\xE3\x81", "あ"), 2, "truncated three byte char is 2 units");
    expect_size(jp_edit_distance::levenshtein("\xC0\x80", ""), 2, "overlong encoding is 2 units");
    expect_size(jp_edit_distance::levenshtein("\xED\xA0\x80", ""), 3, "surrogate bytes are 3 units");
}

/*
{
  "責務": { "test_within_limit": "levenshtein_within が上限以下なら正しい距離、超えるなら limit + 1 を返すことを検査する" },
  "処理": [
    "距離 6 の組（abcdef と uvwxyz）で、上限 6 のとき 6 を返すことを確かめる",
    "同じ組で、上限 2 のとき limit + 1（3）を返すことを確かめる（距離 6 と区別できる値）",
    "上限 0 のとき、違う文字列は 1、同じ文字列は 0 を返すことを確かめる",
    "同じ文字列の距離（0）は、どの上限でも 0 を返すことを確かめる",
    "「猫」と「犬」の距離（1）は、上限 1 で 1、上限 0 で 1 を返すことを確かめる",
    "上限に std::size_t の最大値を渡すと levenshtein と同じ値になることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_within_limit() {
    expect_size(jp_edit_distance::levenshtein_within("abcdef", "uvwxyz", 6), 6, "within 6 returns 6");
    expect_size(jp_edit_distance::levenshtein_within("abcdef", "uvwxyz", 2), 3, "over limit 2 returns 3");
    expect_size(jp_edit_distance::levenshtein_within("abc", "abd", 0), 1, "limit 0 with diff returns 1");
    expect_size(jp_edit_distance::levenshtein_within("abc", "abc", 0), 0, "limit 0 with same returns 0");
    expect_size(jp_edit_distance::levenshtein_within("東京", "東京", 5), 0, "same within any limit is 0");
    expect_size(jp_edit_distance::levenshtein_within("猫", "犬", 1), 1, "neko inu within 1 is 1");
    expect_size(jp_edit_distance::levenshtein_within("猫", "犬", 0), 1, "neko inu within 0 is 1");
    const std::size_t max_limit = std::numeric_limits<std::size_t>::max();
    expect_size(jp_edit_distance::levenshtein_within("kitten", "sitting", max_limit),
                jp_edit_distance::levenshtein("kitten", "sitting"),
                "max limit equals levenshtein");
}

/*
{
  "責務": { "test_within_matches_levenshtein": "levenshtein_within が、levenshtein の値から決まる期待値と一致することを総当たりで検査する" },
  "処理": [
    "いくつかの文字列の全組み合わせを作る",
    "上限 0 から 8 までそれぞれについて、距離 d が上限以下なら d、超えるなら上限 + 1 が返ることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["期待値は levenshtein の結果から計算するため、打ち切りの実装とは独立した基準になる"]
}
*/
void test_within_matches_levenshtein() {
    const std::vector<std::string> samples = {
        "",
        "abc",
        "kitten",
        "sitting",
        "日本語",
        "日本",
        "あいう",
        "あかさたな",
        "\xFF\xFE",
        "a\xFF" "b",
    };
    for (const auto& a : samples) {
        for (const auto& b : samples) {
            const std::size_t d = jp_edit_distance::levenshtein(a, b);
            for (std::size_t limit = 0; limit <= 8; ++limit) {
                const std::size_t expected = d > limit ? limit + 1 : d;
                expect_size(jp_edit_distance::levenshtein_within(a, b, limit), expected,
                            "within matches levenshtein for all limits");
            }
        }
    }
}

/*
{
  "責務": { "test_long_text": "長い文字列でも動的計画法の結果が正しいことを検査する" },
  "処理": [
    "「あ」を 300 文字と「い」を 300 文字並べた列の距離が 300 であることを確かめる",
    "同じ長さの列どうしの距離が 0 であることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_long_text() {
    std::string a;
    std::string b;
    for (int i = 0; i < 300; ++i) {
        a += "あ";
        b += "い";
    }
    expect_size(jp_edit_distance::levenshtein(a, b), 300, "300 vs 300 different kana is 300");
    expect_size(jp_edit_distance::levenshtein(a, a), 0, "300 same kana is 0");
}

}  // namespace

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
    test_kanji_kana_substitution();
    test_codepoint_unit();
    test_symmetry();
    test_known_values();
    test_invalid_utf8();
    test_within_limit();
    test_within_matches_levenshtein();
    test_long_text();

    std::printf("jp_edit_distance tests: %d checks, %d failures\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
