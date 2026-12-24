#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <vector>

#include "jp_union_find.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_result": "1 件の検査の結果を数え、失敗したら場所を標準エラーに表示する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、式と場所を表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "file": "検査した場所のファイル名",
    "line": "検査した場所の行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と場所を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ばれる"]
}
*/
void check_result(bool ok, const char* expr, const char* file, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (%s:%d)\n", expr, file, line);
    }
}

// 条件を検査する。失敗時は式と場所を表示する
#define CHECK(cond) check_result(static_cast<bool>(cond), #cond, __FILE__, __LINE__)

/*
{
  "責務": { "expect_out_of_range": "式が std::out_of_range を投げるかを検査する" },
  "処理": [
    "式を実行し、std::out_of_range を捕まえたら成功とする",
    "例外が出ない、または別の例外なら失敗とする"
  ],
  "引数": {
    "f": "検査する処理（引数なしで呼べる関数オブジェクト）",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["他の例外は捕まえず、テストの外へ伝える"]
}
*/
template <typename F>
void expect_out_of_range(F f, const char* label) {
    ++g_checks;
    bool thrown = false;
    try {
        f();
    } catch (const std::out_of_range&) {
        thrown = true;
    }
    if (!thrown) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s（std::out_of_range が投げられなかった）\n", label);
    }
}

/*
{
  "責務": { "brute_same": "総当たりで作った群のラベルから、二つの要素が同じ群かを返す" },
  "処理": [
    "両方の要素のラベルを比べる"
  ],
  "引数": {
    "label": "要素ごとの群のラベル",
    "a": "調べる要素の一方",
    "b": "調べる要素の他方"
  },
  "戻り値": { "同一": "同じラベルなら true" },
  "副作用": {},
  "エラー": {},
  "補足": ["union_find の結果を正解と比べるための基準の実装"]
}
*/
bool brute_same(const std::vector<std::size_t>& label, std::size_t a, std::size_t b) {
    return label[a] == label[b];
}

/*
{
  "責務": { "brute_unite": "総当たりのラベルで、要素 a と b の群を併合する" },
  "処理": [
    "a と b のラベルが同じなら何もせず false を返す",
    "b 側のラベルをすべて a 側のラベルに書き換え、true を返す"
  ],
  "引数": {
    "label": "要素ごとの群のラベル（書き換える）",
    "a": "併合する要素の一方",
    "b": "併合する要素の他方"
  },
  "戻り値": { "併合": "併合が起きたら true" },
  "副作用": { "label": "b 側のラベルを a 側のラベルに書き換える" },
  "エラー": {},
  "補足": ["要素数が小さいため、全件を走査しても十分速い"]
}
*/
bool brute_unite(std::vector<std::size_t>& label, std::size_t a, std::size_t b) {
    const std::size_t la = label[a];
    const std::size_t lb = label[b];
    if (la == lb) {
        return false;
    }
    for (auto& l : label) {
        if (l == lb) {
            l = la;
        }
    }
    return true;
}

/*
{
  "責務": { "count_labels": "総当たりのラベルに含まれる、互いに異なる群の数を数える" },
  "処理": [
    "各ラベルが初めて出てくるかを調べ、初めてなら数える"
  ],
  "引数": {
    "label": "要素ごとの群のラベル"
  },
  "戻り値": { "群の数": "異なるラベルの数" },
  "副作用": {},
  "エラー": {},
  "補足": ["要素数が小さいため、二重の走査で数える"]
}
*/
std::size_t count_labels(const std::vector<std::size_t>& label) {
    std::size_t count = 0;
    for (std::size_t i = 0; i < label.size(); ++i) {
        bool first = true;
        for (std::size_t j = 0; j < i; ++j) {
            if (label[j] == label[i]) {
                first = false;
                break;
            }
        }
        if (first) {
            ++count;
        }
    }
    return count;
}

/*
{
  "責務": { "test_single": "要素が 1 つだけの集合の動きを検査する" },
  "処理": [
    "群の数が 1 であることを確かめる",
    "同じ要素同士は同一で、併合は起きないことを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_single() {
    jp_union_find::union_find uf(1);
    CHECK(uf.group_count() == 1);
    CHECK(uf.find(0) == 0);
    CHECK(uf.same(0, 0));
    CHECK(!uf.unite(0, 0));
    CHECK(uf.group_count() == 1);
}

/*
{
  "責務": { "test_empty": "要素数 0 の集合の動きを検査する" },
  "処理": [
    "群の数が 0 であることを確かめる",
    "どの要素を指定しても std::out_of_range になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_empty() {
    jp_union_find::union_find uf(0);
    CHECK(uf.group_count() == 0);
    expect_out_of_range([&uf] { uf.find(0); }, "空の集合の find");
}

/*
{
  "責務": { "test_basic": "併合と同一判定の基本的な動きを検査する" },
  "処理": [
    "初めは互いに別の群であることを確かめる",
    "併合が起きたら true、同じ群への併合は false を返すことを確かめる",
    "全部を併合すると群の数が 1 になることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_basic() {
    jp_union_find::union_find uf(5);
    CHECK(uf.group_count() == 5);
    CHECK(!uf.same(0, 1));
    CHECK(uf.unite(0, 1));
    CHECK(uf.same(0, 1));
    CHECK(uf.group_count() == 4);
    // 既に同じ群への併合は、何も起きないため false
    CHECK(!uf.unite(1, 0));
    CHECK(uf.group_count() == 4);
    CHECK(uf.unite(2, 3));
    CHECK(uf.unite(1, 3));
    CHECK(uf.same(0, 2));
    CHECK(!uf.same(0, 4));
    CHECK(uf.group_count() == 2);
    CHECK(uf.unite(4, 0));
    CHECK(uf.group_count() == 1);
    for (std::size_t i = 0; i < 5; ++i) {
        CHECK(uf.same(0, i));
    }
}

/*
{
  "責務": { "test_all_unite": "全要素を一列に併合した場合の動きを検査する" },
  "処理": [
    "隣り合う要素を順に併合し、群の数が 1 ずつ減ることを確かめる",
    "最後に全要素が同じ代表元を持つことを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": []
}
*/
void test_all_unite() {
    const std::size_t n = 100;
    jp_union_find::union_find uf(n);
    for (std::size_t i = 0; i + 1 < n; ++i) {
        CHECK(uf.unite(i, i + 1));
        CHECK(uf.group_count() == n - i - 1);
    }
    const std::size_t root = uf.find(0);
    bool all_same_root = true;
    for (std::size_t i = 0; i < n; ++i) {
        all_same_root = all_same_root && (uf.find(i) == root);
    }
    CHECK(all_same_root);
}

/*
{
  "責務": { "test_long_chain": "大きな要素数で連鎖的に併合しても、再帰で落ちないことを検査する" },
  "処理": [
    "10 万要素を先頭から順に併合する",
    "群の数と、末尾の要素の代表元が先頭と一致することを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["反復で経路圧縮するため、深さに関係なく動く"]
}
*/
void test_long_chain() {
    const std::size_t n = 100000;
    jp_union_find::union_find uf(n);
    for (std::size_t i = 0; i + 1 < n; ++i) {
        uf.unite(i, i + 1);
    }
    CHECK(uf.group_count() == 1);
    CHECK(uf.same(0, n - 1));
    CHECK(uf.find(n - 1) == uf.find(0));
}

/*
{
  "責務": { "test_out_of_range": "範囲外の要素番号で std::out_of_range が投げられることを検査する" },
  "処理": [
    "find・unite・same に要素数以上の値を渡し、例外を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["範囲の最後の値（n - 1）は例外にならないことも確かめる"]
}
*/
void test_out_of_range() {
    jp_union_find::union_find uf(3);
    expect_out_of_range([&uf] { uf.find(3); }, "find(3)");
    expect_out_of_range([&uf] { uf.unite(0, 3); }, "unite(0, 3)");
    expect_out_of_range([&uf] { uf.unite(3, 0); }, "unite(3, 0)");
    expect_out_of_range([&uf] { uf.same(0, 3); }, "same(0, 3)");
    expect_out_of_range([&uf] { uf.same(3, 0); }, "same(3, 0)");
    // 範囲内の最後の要素は例外にならない
    CHECK(uf.find(2) == 2);
    CHECK(!uf.same(2, 0));
}

/*
{
  "責務": { "test_random": "ランダムな併合列を総当たりの結果と比べる" },
  "処理": [
    "要素数を変えながら、乱数で併合を繰り返す",
    "併合のたびに、全ての組の同一判定と群の数を総当たりの結果と比べる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査カウンタ": "検査数と失敗数を更新する" },
  "エラー": {},
  "補足": ["乱数の種を固定し、毎回同じ列で検査する"]
}
*/
void test_random() {
    std::mt19937 rng(20261223u);
    for (std::size_t n = 1; n <= 30; ++n) {
        jp_union_find::union_find uf(n);
        std::vector<std::size_t> label(n);
        for (std::size_t i = 0; i < n; ++i) {
            label[i] = i;
        }
        std::uniform_int_distribution<std::size_t> pick(0, n - 1);
        for (int step = 0; step < 60; ++step) {
            const std::size_t a = pick(rng);
            const std::size_t b = pick(rng);
            const bool expected_merge = brute_unite(label, a, b);
            CHECK(uf.unite(a, b) == expected_merge);
            CHECK(uf.group_count() == count_labels(label));
            // 全ての組で同一判定を比べる
            bool all_match = true;
            for (std::size_t x = 0; x < n; ++x) {
                for (std::size_t y = 0; y < n; ++y) {
                    all_match = all_match && (uf.same(x, y) == brute_same(label, x, y));
                }
            }
            CHECK(all_match);
        }
    }
}

}  // namespace

int main() {
    test_single();
    test_empty();
    test_basic();
    test_all_unite();
    test_long_chain();
    test_out_of_range();
    test_random();

    std::printf("検査 %d 件、失敗 %d 件\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
