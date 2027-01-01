#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "jp_bktree.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_impl": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、式と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "line": "検査を書いた行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_impl(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL (line %d): %s\n", line, expr);
    }
}

// 条件を検査する。失敗時は式と行番号を表示する
#define CHECK(cond) check_impl((cond), #cond, __LINE__)

/*
{
  "責務": { "make_random_word": "ASCII と日本語の文字からなる乱数の語を作る" },
  "処理": [
    "乱数で長さを 0 から max_len の間に決める",
    "各位置で文字の候補から乱数で 1 文字を選び、連結する"
  ],
  "引数": {
    "rng": "乱数生成器（呼び出し側が種を決める）",
    "max_len": "語の最大の文字数"
  },
  "戻り値": {
    "word": "作った語（UTF-8 のバイト列）"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["候補は少数にして、近い語が多く現れるようにする"]
}
*/
std::string make_random_word(std::mt19937& rng, std::size_t max_len) {
    // 候補の文字。ASCII と、3 バイトの UTF-8 の日本語を混ぜる
    static const std::vector<std::string> alphabet = {"a", "b", "c", "d", "あ", "い", "漢"};
    std::uniform_int_distribution<std::size_t> len_dist(0, max_len);
    std::uniform_int_distribution<std::size_t> char_dist(0, alphabet.size() - 1);
    const std::size_t len = len_dist(rng);
    std::string word;
    for (std::size_t i = 0; i < len; ++i) {
        word += alphabet[char_dist(rng)];
    }
    return word;
}

/*
{
  "責務": { "linear_search": "全ての語を 1 つずつ比べる線形探索で、期待する検索結果を作る（検査の基準）" },
  "処理": [
    "語の集合の各語について、問い合わせとの編集距離を求める",
    "距離が閾値以下の語を結果に加える",
    "辞書順に並べて返す"
  ],
  "引数": {
    "words": "登録した語の集合",
    "query": "問い合わせの語",
    "threshold": "許す編集距離の上限"
  },
  "戻り値": {
    "matches": "閾値以下の語の列（辞書順）"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["BK 木の結果と比べるため、距離関数は jp_bktree::levenshtein_distance を使う"]
}
*/
std::vector<std::string> linear_search(const std::set<std::string>& words, std::string_view query, int threshold) {
    std::vector<std::string> matches;
    for (const std::string& w : words) {
        if (jp_bktree::levenshtein_distance(query, w) <= static_cast<std::size_t>(threshold)) {
            matches.push_back(w);
        }
    }
    return matches;
}

// 既知の例で、編集距離が仕様どおりか確かめる（コードポイント単位で数える）
void test_known_distances() {
    CHECK(jp_bktree::levenshtein_distance("", "") == 0);
    CHECK(jp_bktree::levenshtein_distance("abc", "") == 3);
    CHECK(jp_bktree::levenshtein_distance("kitten", "sitting") == 3);
    CHECK(jp_bktree::levenshtein_distance("flaw", "lawn") == 2);
    // 日本語は 1 文字（コードポイント）を 1 として数える
    CHECK(jp_bktree::levenshtein_distance("東京都", "東京府") == 1);
    CHECK(jp_bktree::levenshtein_distance("日本", "日本語") == 1);
    // 不正な UTF-8 のバイトは 1 バイトずつ別の文字として扱う
    CHECK(jp_bktree::levenshtein_distance("\xFF", "\xFE") == 1);
    CHECK(jp_bktree::levenshtein_distance("\xFF", "\xFF") == 0);
    // 4 バイトの文字（絵文字）は 1 文字として数える
    CHECK(jp_bktree::levenshtein_distance("\xF0\x9F\x98\x80", "") == 1);
    // 途中で切れた UTF-8 は、残りのバイトを 1 バイトずつ数える（2 バイトで 2 文字）
    CHECK(jp_bktree::levenshtein_distance("\xE3\x81", "") == 2);
}

// 重複は追加されず、追加の結果が true/false で分かる
void test_insert_dedup() {
    jp_bktree::BkTree tree = jp_bktree::bktree_new();
    CHECK(jp_bktree::bktree_insert(tree, "apple"));
    CHECK(!jp_bktree::bktree_insert(tree, "apple"));
    CHECK(jp_bktree::bktree_insert(tree, "apply"));
    CHECK(tree.nodes.size() == 2);
    // 空の語も 1 語として扱える
    CHECK(jp_bktree::bktree_insert(tree, ""));
    CHECK(!jp_bktree::bktree_insert(tree, ""));
    CHECK(tree.nodes.size() == 3);
}

// 閾値 0 は完全一致だけを返す
void test_exact_match_threshold_zero() {
    jp_bktree::BkTree tree = jp_bktree::bktree_new();
    for (const char* w : {"りんご", "みかん", "ぶどう"}) {
        jp_bktree::bktree_insert(tree, w);
    }
    const std::vector<std::string> hit = jp_bktree::bktree_search(tree, "みかん", 0);
    CHECK(hit.size() == 1);
    CHECK(hit.size() == 1 && hit[0] == "みかん");
    // 1 文字違うだけの語は、閾値 0 では返らない
    CHECK(jp_bktree::bktree_search(tree, "みかも", 0).empty());
}

// 空の木の検索は空の結果を返す
void test_empty_tree() {
    jp_bktree::BkTree tree = jp_bktree::bktree_new();
    CHECK(jp_bktree::bktree_search(tree, "x", 3).empty());
}

// 負の閾値は std::invalid_argument になる
void test_negative_threshold() {
    jp_bktree::BkTree tree = jp_bktree::bktree_new();
    jp_bktree::bktree_insert(tree, "x");
    bool threw = false;
    try {
        jp_bktree::bktree_search(tree, "x", -1);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
}

// 乱数の語彙で、全件線形探索と結果が一致する
void test_random_matches_linear() {
    for (unsigned seed = 1; seed <= 4; ++seed) {
        std::mt19937 rng(seed);
        std::set<std::string> words;
        jp_bktree::BkTree tree = jp_bktree::bktree_new();
        for (int i = 0; i < 300; ++i) {
            const std::string w = make_random_word(rng, 6);
            const bool added = jp_bktree::bktree_insert(tree, w);
            // 集合への追加結果と木の追加結果が一致するか
            CHECK(added == words.insert(w).second);
        }
        CHECK(tree.nodes.size() == words.size());
        for (int q = 0; q < 60; ++q) {
            const std::string query = make_random_word(rng, 6);
            for (int threshold = 0; threshold <= 3; ++threshold) {
                CHECK(jp_bktree::bktree_search(tree, query, threshold) == linear_search(words, query, threshold));
            }
        }
    }
}

// 日本語の別名が、英語名と同じ結果を返す
void test_japanese_alias() {
    jp_bktree::BkTree a = jp_bktree::bktree_new();
    jp_bktree::BkTree b = jp_bktree::BK木_作成();
    for (const char* w : {"東京", "京都", "大阪", "東京都"}) {
        CHECK(jp_bktree::bktree_insert(a, w) == jp_bktree::BK木_追加(b, w));
    }
    CHECK(jp_bktree::bktree_search(a, "東京", 1) == jp_bktree::BK木_検索(b, "東京", 1));
    // 東京（距離 0）と東京都（距離 1）だけが入る。京都は距離 2、大阪は距離 2 以上
    const std::vector<std::string> expected = {"東京", "東京都"};
    CHECK(jp_bktree::BK木_検索(b, "東京", 1) == expected);
}

}  // namespace

int main() {
    test_known_distances();
    test_insert_dedup();
    test_exact_match_threshold_zero();
    test_empty_tree();
    test_negative_threshold();
    test_random_matches_linear();
    test_japanese_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
