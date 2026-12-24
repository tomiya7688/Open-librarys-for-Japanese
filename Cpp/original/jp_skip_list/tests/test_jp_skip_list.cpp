#include "jp_skip_list.hpp"

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
#include <string>
#include <utility>
#include <vector>

namespace {

/* 検査件数と失敗件数を数える共有状態。 */
int g_checks = 0;
int g_failures = 0;

/*
{
  "責務": { "record_check": "1件の検査結果を記録し、失敗なら場所と式を表示する" },
  "処理": ["検査件数を1増やす", "条件が偽なら失敗件数を増やして表示する"],
  "引数": {
    "ok": "検査の結果（真なら成功）",
    "expr": "検査した式の文字列",
    "file": "検査した場所のファイル名",
    "line": "検査した場所の行番号"
  },
  "戻り値": {},
  "副作用": { "g_checks・g_failures": "件数が増える", "標準出力": "失敗時に1行表示する" },
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void record_check(bool ok, const char* expr, const char* file, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::printf("失敗: %s:%d: %s\n", file, line, expr);
    }
}

}  // namespace

#define CHECK(cond) record_check((cond), #cond, __FILE__, __LINE__)

using jp_skip_list::skip_list;

/*
{
  "責務": { "check_same_as_map": "skip_list の内容が std::map と同じ順序・同じ値かを検査する" },
  "処理": [
    "for_each で得た列を、std::map の先頭から順に比べる",
    "件数が一致するかを比べる"
  ],
  "引数": {
    "list": "検査対象の辞書",
    "expected": "正解として使う std::map"
  },
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": ["列の順序が昇順であることも、map と同じ列であることで確かめる"]
}
*/
void check_same_as_map(const skip_list<int, int>& list, const std::map<int, int>& expected) {
    CHECK(list.size() == expected.size());

    // for_each の列を std::map と先頭から比べる
    std::vector<std::pair<int, int>> actual;
    list.for_each([&actual](const int& k, const int& v) { actual.emplace_back(k, v); });
    CHECK(actual.size() == expected.size());

    std::size_t index = 0;
    for (const auto& kv : expected) {
        if (index >= actual.size()) {
            break;
        }
        CHECK(actual[index].first == kv.first);
        CHECK(actual[index].second == kv.second);
        ++index;
    }
}

/*
{
  "責務": { "test_basic": "空の辞書、挿入、置き換え、削除の基本動作を検査する" },
  "処理": [
    "空の辞書で find と erase を試す",
    "挿入の戻り値と find の結果を確かめる",
    "同じキーの挿入で値が置き換わり、false になることを確かめる",
    "削除の戻り値と、削除後の find を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": []
}
*/
void test_basic() {
    skip_list<int, int> list;
    CHECK(list.size() == 0);
    CHECK(list.find(1) == nullptr);
    CHECK(list.erase(1) == false);

    CHECK(list.insert(5, 50) == true);
    CHECK(list.size() == 1);
    int* p = list.find(5);
    CHECK(p != nullptr);
    if (p != nullptr) {
        CHECK(*p == 50);
    }

    // 同じキーは値の置き換えになり、要素数は増えない
    CHECK(list.insert(5, 55) == false);
    CHECK(list.size() == 1);
    p = list.find(5);
    CHECK(p != nullptr);
    if (p != nullptr) {
        CHECK(*p == 55);
        *p = 60;  // find の戻り値で値を書き換えられる
    }
    CHECK(list.find(5) != nullptr && *list.find(5) == 60);

    CHECK(list.erase(5) == true);
    CHECK(list.size() == 0);
    CHECK(list.find(5) == nullptr);
    CHECK(list.erase(5) == false);
}

/*
{
  "責務": { "test_order": "挿入の順序によらず、for_each が昇順の列を返すことを検査する" },
  "処理": [
    "昇順、降順、交互の順で挿入する",
    "それぞれ for_each の列が昇順になることを確かめる",
    "一部を削除した後も昇順が保たれることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": []
}
*/
void test_order() {
    // 昇順の挿入
    {
        skip_list<int, int> list;
        std::map<int, int> expected;
        for (int i = 0; i < 300; ++i) {
            list.insert(i, i * 2);
            expected[i] = i * 2;
        }
        check_same_as_map(list, expected);
    }

    // 降順の挿入
    {
        skip_list<int, int> list;
        std::map<int, int> expected;
        for (int i = 299; i >= 0; --i) {
            list.insert(i, -i);
            expected[i] = -i;
        }
        check_same_as_map(list, expected);
    }

    // 交互の挿入と、その後の削除
    {
        skip_list<int, int> list;
        std::map<int, int> expected;
        for (int i = 0; i < 150; ++i) {
            const int a = i;
            const int b = 299 - i;
            list.insert(a, a);
            list.insert(b, b);
            expected[a] = a;
            expected[b] = b;
        }
        for (int i = 0; i < 300; i += 3) {
            CHECK(list.erase(i) == (expected.erase(i) == 1));
        }
        check_same_as_map(list, expected);
    }
}

/*
{
  "責務": { "test_random_against_map": "乱数の操作列を skip_list と std::map の両方に行い、結果を突き合わせる" },
  "処理": [
    "seed ごとに、挿入・検索・削除をランダムに行う",
    "各操作の戻り値と検索結果を std::map と比べる",
    "一定の間隔で全体を比べる"
  ],
  "引数": {
    "seed": "乱数の初期値（skip_list と操作列の両方に使う）",
    "operations": "行う操作の回数"
  },
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": ["キーの範囲を狭くして、置き換えと削除が頻繁に起きるようにする"]
}
*/
void test_random_against_map(std::uint64_t seed, int operations) {
    skip_list<int, int> list(seed);
    std::map<int, int> expected;
    std::mt19937 rng(static_cast<std::mt19937::result_type>(seed));
    std::uniform_int_distribution<int> key_dist(0, 499);
    std::uniform_int_distribution<int> op_dist(0, 9);
    std::uniform_int_distribution<int> value_dist(-1000000, 1000000);

    for (int step = 0; step < operations; ++step) {
        const int key = key_dist(rng);
        const int op = op_dist(rng);

        if (op < 5) {
            // 挿入（置き換えを含む）
            const int value = value_dist(rng);
            const bool inserted = list.insert(key, value);
            const bool expected_inserted = expected.find(key) == expected.end();
            expected[key] = value;
            CHECK(inserted == expected_inserted);
        } else if (op < 8) {
            // 削除
            const bool erased = list.erase(key);
            const bool expected_erased = expected.erase(key) == 1;
            CHECK(erased == expected_erased);
        } else {
            // 検索
            const int* found = list.find(key);
            const auto it = expected.find(key);
            if (it == expected.end()) {
                CHECK(found == nullptr);
            } else {
                CHECK(found != nullptr);
                if (found != nullptr) {
                    CHECK(*found == it->second);
                }
            }
        }

        CHECK(list.size() == expected.size());

        // 一定の間隔で全体の順序と内容を比べる
        if (step % 1000 == 999) {
            check_same_as_map(list, expected);
        }
    }
    check_same_as_map(list, expected);
}

/*
{
  "責務": { "test_large_and_drain": "多数の要素を入れてから全て削除し、空に戻ることを検査する" },
  "処理": [
    "乱数の順で多数のキーを挿入する",
    "全ての要素を別の乱数の順で削除する",
    "途中と最後に、検索と要素数を確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": ["破棄時の再帰を使わない実装を、大きな件数で確かめる"]
}
*/
void test_large_and_drain() {
    const int count = 100000;
    std::vector<int> keys(count);
    for (int i = 0; i < count; ++i) {
        keys[static_cast<std::size_t>(i)] = i;
    }
    std::mt19937 rng(12345U);
    std::shuffle(keys.begin(), keys.end(), rng);

    skip_list<int, int> list(7);
    for (const int k : keys) {
        CHECK(list.insert(k, k + 1));
    }
    CHECK(list.size() == static_cast<std::size_t>(count));

    std::shuffle(keys.begin(), keys.end(), rng);
    std::size_t removed = 0;
    for (const int k : keys) {
        CHECK(list.erase(k));
        ++removed;
        if (removed % 25000 == 0) {
            CHECK(list.size() == static_cast<std::size_t>(count) - removed);
        }
    }
    CHECK(list.size() == 0);
    CHECK(list.find(0) == nullptr);

    // 空になった後も再び使える
    CHECK(list.insert(1, 2));
    CHECK(list.find(1) != nullptr && *list.find(1) == 2);
}

/*
{
  "責務": { "test_string_values": "非数値の値（std::string）が正しく保存と置き換えられることを検査する" },
  "処理": [
    "文字列を値として挿入し、find で読む",
    "同じキーに長い文字列を入れて置き換える",
    "削除後に値が見えなくなることを確かめる"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "検査件数・失敗件数": "CHECK により増える" },
  "補足": ["値の移動が正しく動くことを間接的に確かめる"]
}
*/
void test_string_values() {
    skip_list<std::string, std::string> list;
    CHECK(list.insert("りんご", "apple"));
    CHECK(list.insert("みかん", "orange"));
    CHECK(!list.insert("りんご", std::string(100, 'x')));

    std::string* p = list.find("りんご");
    CHECK(p != nullptr);
    if (p != nullptr) {
        CHECK(p->size() == 100);
    }
    CHECK(list.find("ばなな") == nullptr);
    CHECK(list.erase("みかん"));
    CHECK(list.find("みかん") == nullptr);
    CHECK(list.size() == 1);
}

/*
{
  "責務": { "main": "全ての検査を実行し、検査件数と失敗件数を表示する" },
  "処理": [
    "基本動作、順序、乱数の突き合わせ、大量データ、文字列値の検査を順に行う",
    "件数を表示する",
    "失敗が1件でもあれば非 0 で終了する"
  ],
  "引数": {},
  "戻り値": { "int": "失敗が無ければ 0、あれば 1" },
  "副作用": { "標準出力": "件数と失敗の内容を表示する" },
  "補足": []
}
*/
int main() {
    test_basic();
    test_order();
    // seed を変えて、異なる段の決まり方でも std::map と一致することを確かめる
    test_random_against_map(0, 20000);
    test_random_against_map(1, 20000);
    test_random_against_map(0xDEADBEEFULL, 20000);
    test_large_and_drain();
    test_string_values();

    std::printf("検査件数: %d\n", g_checks);
    std::printf("失敗件数: %d\n", g_failures);
    return g_failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
