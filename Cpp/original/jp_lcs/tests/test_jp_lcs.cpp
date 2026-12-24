#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_lcs.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_eq": "期待する値と実際の値が等しいかを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "値が違えば失敗数を増やし、標準エラーに検査名と両方の値を表示する"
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
  "補足": ["比較は == を使うため、文字列や数値の両方に使える"]
}
*/
template <typename T, typename U>
void expect_eq(const T& actual, const U& expected, const char* label) {
    ++g_checks;
    if (!(actual == expected)) {
        ++g_failures;
        std::fprintf(stderr, "失敗: %s\n", label);
    }
}

/*
{
  "責務": { "expect_true": "条件が真であることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、標準エラーに検査名を表示する"
  ],
  "引数": {
    "condition": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "補足": []
}
*/
void expect_true(bool condition, const char* label) {
    ++g_checks;
    if (!condition) {
        ++g_failures;
        std::fprintf(stderr, "失敗: %s\n", label);
    }
}

/*
{
  "責務": { "expect_invalid": "関数が std::invalid_argument を投げることを検査する" },
  "処理": [
    "検査数を 1 増やす",
    "関数を呼び、std::invalid_argument が投げられれば成功とする",
    "投げられなかった場合や別の例外の場合は失敗数を増やす"
  ],
  "引数": {
    "fn": "検査する関数（引数なしで呼べるラムダ）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": { "その他の例外": "std::invalid_argument 以外は失敗として数える" },
  "補足": []
}
*/
template <typename F>
void expect_invalid(F fn, const char* label) {
    ++g_checks;
    try {
        fn();
    } catch (const std::invalid_argument&) {
        return;
    } catch (...) {
        ++g_failures;
        std::fprintf(stderr, "失敗（想定外の例外）: %s\n", label);
        return;
    }
    ++g_failures;
    std::fprintf(stderr, "失敗（例外が出ない）: %s\n", label);
}

/*
{
  "責務": { "encode_utf8": "コードポイントの列を UTF-8 の文字列へ変換する（検査用）" },
  "処理": [
    "各コードポイントを 1 バイトから 4 バイトの UTF-8 にする",
    "結果を連結して返す"
  ],
  "引数": { "cps": "変換するコードポイントの列（サロゲートや範囲外は含めない）" },
  "戻り値": { "text": "UTF-8 の文字列" },
  "副作用": {},
  "エラー": [],
  "補足": ["入力は検査用に正しい値だけを渡す前提"]
}
*/
std::string encode_utf8(const std::vector<char32_t>& cps) {
    // 結果の UTF-8 文字列
    std::string out;
    for (const char32_t cp : cps) {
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
  "責務": { "is_subsequence": "部分列 sub が列 whole の部分列かを判定する" },
  "処理": [
    "sub の各文字を、whole の先頭から順に探す",
    "見つからなければ偽を返す"
  ],
  "引数": {
    "sub": "候補の部分列",
    "whole": "元の列"
  },
  "戻り値": { "ok": "部分列なら真" },
  "副作用": {},
  "エラー": [],
  "補足": []
}
*/
bool is_subsequence(const std::u32string& sub, const std::u32string& whole) {
    // whole 上の現在位置
    std::size_t pos = 0;
    for (const char32_t c : sub) {
        while (pos < whole.size() && whole[pos] != c) {
            ++pos;
        }
        if (pos == whole.size()) {
            return false;
        }
        ++pos;
    }
    return true;
}

/*
{
  "責務": { "brute_lcs_length": "全部分列を総当たりして LCS 長を求める（検査の正解用）" },
  "処理": [
    "a の部分列を、ビットマスクで全て列挙する",
    "各部分列が b の部分列なら、その長さを最大値として更新する"
  ],
  "引数": {
    "a": "1 つ目の列（長さ 12 以下を前提）",
    "b": "2 つ目の列"
  },
  "戻り値": { "best": "LCS の長さ" },
  "副作用": {},
  "エラー": [],
  "補足": ["指数時間のため、小さい入力だけに使う"]
}
*/
std::size_t brute_lcs_length(const std::u32string& a, const std::u32string& b) {
    // 最大の長さ
    std::size_t best = 0;
    for (std::size_t mask = 0; mask < (std::size_t{1} << a.size()); ++mask) {
        // mask が選んだ部分列
        std::u32string sub;
        for (std::size_t k = 0; k < a.size(); ++k) {
            if ((mask >> k) & 1U) {
                sub.push_back(a[k]);
            }
        }
        if (sub.size() > best && is_subsequence(sub, b)) {
            best = sub.size();
        }
    }
    return best;
}

/*
{
  "責務": { "next_random": "検査用の決定的な乱数を返す（線形合同法）" },
  "処理": ["状態を更新し、上位ビットを返す"],
  "引数": { "state": "乱数の状態（更新される）" },
  "戻り値": { "value": "0 以上 2^32 未満の乱数" },
  "副作用": { "state": "次の乱数のために更新する" },
  "エラー": [],
  "補足": ["同じ検査を何度実行しても同じ結果になるように固定の種を使う"]
}
*/
std::uint32_t next_random(std::uint64_t& state) {
    state = state * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<std::uint32_t>(state >> 33U);
}

/*
{
  "責務": { "test_known_examples": "既知の例で LCS 長と LCS 列を検査する" },
  "処理": [
    "英字の古典例で長さと列を検査する",
    "日本語の例で長さと列を検査する",
    "4 バイトの文字を含む例を検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": [],
  "補足": ["期待値は手で求めた値を使う"]
}
*/
void test_known_examples() {
    // 英字の古典例
    expect_eq(jp_lcs::lcs_length("AGGTAB", "GXTXAYB"), std::size_t{4}, "AGGTAB/GXTXAYB 長さ");
    expect_eq(jp_lcs::lcs("AGGTAB", "GXTXAYB"), std::u32string(U"GTAB"), "AGGTAB/GXTXAYB 列");
    expect_eq(jp_lcs::lcs_length("ABCBDAB", "BDCABA"), std::size_t{4}, "ABCBDAB/BDCABA 長さ");
    expect_eq(jp_lcs::lcs_length("abc", "abc"), std::size_t{3}, "同一文字列");
    expect_eq(jp_lcs::lcs_length("abc", "def"), std::size_t{0}, "共通なし");
    // 日本語の例
    expect_eq(jp_lcs::lcs_length("日本語", "日本語"), std::size_t{3}, "日本語 同一");
    expect_eq(jp_lcs::lcs("東京都", "京都"), std::u32string(U"京都"), "東京都/京都 列");
    expect_eq(jp_lcs::lcs_length("こんにちは", "こんばんは"), std::size_t{3}, "こんにちは/こんばんは 長さ");
    expect_eq(jp_lcs::lcs("こんにちは", "こんばんは"), std::u32string(U"こんは"), "こんにちは/こんばんは 列");
    // 4 バイトの文字（絵文字）
    expect_eq(jp_lcs::lcs_length("\xF0\x9F\x98\x80" "a", "a\xF0\x9F\x98\x80"), std::size_t{1}, "絵文字 順序違い");
    expect_eq(jp_lcs::lcs("\xF0\x9F\x98\x80" "ab", "a\xF0\x9F\x98\x80" "b"), std::u32string(U"\U0001F600" "b"), "絵文字 列");
}

/*
{
  "責務": { "test_empty_inputs": "空の入力の扱いを検査する" },
  "処理": [
    "両方空、片方空の場合の長さと列を検査する",
    "NUL 文字を含む入力を通常の文字として検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": [],
  "補足": []
}
*/
void test_empty_inputs() {
    expect_eq(jp_lcs::lcs_length("", ""), std::size_t{0}, "空 同士 長さ");
    expect_true(jp_lcs::lcs("", "").empty(), "空 同士 列");
    expect_eq(jp_lcs::lcs_length("abc", ""), std::size_t{0}, "片方空 長さ");
    expect_eq(jp_lcs::lcs_length("", "abc"), std::size_t{0}, "片方空 長さ 逆");
    expect_true(jp_lcs::lcs("abc", "").empty(), "片方空 列");
    // NUL 文字は通常の文字
    const std::string with_nul("a\0b", 3);
    expect_eq(jp_lcs::lcs_length(with_nul, "ab"), std::size_t{2}, "NUL を含む長さ");
}

/*
{
  "責務": { "test_invalid_utf8": "不正な UTF-8 が std::invalid_argument になることを検査する" },
  "処理": [
    "途中で終わる列、続きのバイト不足を検査する",
    "単独の継続バイト、過長形式、サロゲート、範囲外を検査する",
    "lcs と lcs_length の両方で検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": [],
  "補足": ["どの不正入力も、両方の関数で同じ例外になる"]
}
*/
void test_invalid_utf8() {
    // 不正な入力の一覧（名前と値）
    const std::vector<std::string> bad = {
        std::string("\xC3", 1),              // 途中で終わる 2 バイト列
        std::string("\xE6\x97", 2),          // 途中で終わる 3 バイト列
        std::string("\xF0\x9F\x98", 3),      // 途中で終わる 4 バイト列
        std::string("\x80", 1),              // 単独の継続バイト
        std::string("\xC0\xAF", 2),          // 過長形式（'/' の 2 バイト表現）
        std::string("\xE0\x80\xAF", 3),      // 過長形式（3 バイト）
        std::string("\xED\xA0\x80", 3),      // サロゲート U+D800
        std::string("\xF4\x90\x80\x80", 4),  // U+110000（範囲外）
        std::string("\xF8\x88\x80\x80\x80", 5),  // 5 バイト形式
        std::string("a\xFF" "b", 3),         // 0xFF は UTF-8 に現れない
    };
    for (std::size_t k = 0; k < bad.size(); ++k) {
        expect_invalid([&bad, k]() { (void)jp_lcs::lcs_length(bad[k], "abc"); }, "不正 UTF-8 lcs_length（a 側）");
        expect_invalid([&bad, k]() { (void)jp_lcs::lcs(bad[k], "abc"); }, "不正 UTF-8 lcs（a 側）");
        expect_invalid([&bad, k]() { (void)jp_lcs::lcs_length("abc", bad[k]); }, "不正 UTF-8 lcs_length（b 側）");
        expect_invalid([&bad, k]() { (void)jp_lcs::lcs("abc", bad[k]); }, "不正 UTF-8 lcs（b 側）");
    }
}

/*
{
  "責務": { "test_random_against_brute": "小さい乱数入力で総当たりの結果と比べる" },
  "処理": [
    "英字と日本語を混ぜた短い文字列を、決定的な乱数で生成する",
    "lcs_length と総当たりの長さを比べる",
    "lcs_length と lcs の長さを比べる",
    "lcs の結果が両方の部分列になっているかを確かめる",
    "引数を入れ替えても長さが同じかを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": [],
  "補足": ["総当たりは指数時間のため、長さは 0 から 8 に抑える"]
}
*/
void test_random_against_brute() {
    // 文字の候補（ASCII と日本語・絵文字）
    const std::vector<char32_t> alphabet = {U'a', U'b', U'c', U'日', U'本', U'\U0001F600'};
    // 乱数の状態
    std::uint64_t state = 20261223ULL;
    for (int trial = 0; trial < 400; ++trial) {
        // 各文字列の長さは 0..8
        const std::size_t la = next_random(state) % 9U;
        const std::size_t lb = next_random(state) % 9U;
        std::vector<char32_t> ca;
        std::vector<char32_t> cb;
        for (std::size_t k = 0; k < la; ++k) {
            ca.push_back(alphabet[next_random(state) % alphabet.size()]);
        }
        for (std::size_t k = 0; k < lb; ++k) {
            cb.push_back(alphabet[next_random(state) % alphabet.size()]);
        }
        const std::string a = encode_utf8(ca);
        const std::string b = encode_utf8(cb);
        const std::u32string ua(ca.begin(), ca.end());
        const std::u32string ub(cb.begin(), cb.end());

        const std::size_t expected = brute_lcs_length(ua, ub);
        const std::size_t length = jp_lcs::lcs_length(a, b);
        const std::u32string seq = jp_lcs::lcs(a, b);
        expect_eq(length, expected, "乱数 lcs_length と総当たり");
        expect_eq(seq.size(), length, "乱数 lcs の長さと lcs_length");
        expect_true(is_subsequence(seq, ua) && is_subsequence(seq, ub), "乱数 lcs が両方の部分列");
        expect_eq(jp_lcs::lcs_length(b, a), length, "乱数 引数を入れ替えても同じ長さ");
    }
}

/*
{
  "責務": { "test_lcs_tie_breaking": "同じ長さの LCS が複数あるときの選び方を検査する" },
  "処理": [
    "同じ長さの候補が複数ある例で、先頭に近い一致が選ばれることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": [],
  "補足": ["ab と ba の LCS は 1 文字で、先頭の a が選ばれる"]
}
*/
void test_lcs_tie_breaking() {
    expect_eq(jp_lcs::lcs("ab", "ba"), std::u32string(U"a"), "同長の候補 先頭優先");
    expect_eq(jp_lcs::lcs("ax", "xa"), std::u32string(U"a"), "同長の候補 先頭優先 2");
}

}  // namespace

/*
{
  "責務": { "main": "全ての検査を実行し、検査件数と失敗件数を表示する" },
  "処理": [
    "既知の例、空入力、不正 UTF-8、乱数の検査を順に実行する",
    "検査件数と失敗件数を標準出力に表示する",
    "失敗が 1 件でもあれば 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "0 は全て成功、1 は失敗あり" },
  "副作用": { "標準出力": "検査件数と失敗件数を表示する", "標準エラー": "失敗した検査名を表示する" },
  "エラー": [],
  "補足": []
}
*/
int main() {
    test_known_examples();
    test_empty_inputs();
    test_invalid_utf8();
    test_random_against_brute();
    test_lcs_tie_breaking();
    std::printf("検査件数: %d\n", g_checks);
    std::printf("失敗件数: %d\n", g_failures);
    return g_failures == 0 ? 0 : 1;
}
