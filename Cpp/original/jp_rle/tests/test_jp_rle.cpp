#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#include "jp_rle.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_result": "検査の結果を数え、失敗なら検査名を標準エラーへ表示する" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を 1 増やし、検査名を表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_result(bool ok, const std::string& label) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s\n", label.c_str());
    }
}

// 条件を検査し、失敗したら式の文字列と場所を検査名にする
#define CHECK(cond) check_result((cond), std::string(__FILE__) + ":" + std::to_string(__LINE__) + " " #cond)

/*
{
  "責務": { "round_trip_ok": "列を符号化して復号し、元の列と一致するかを検査する" },
  "処理": [
    "rle_encode で符号化する",
    "rle_decode で復号する",
    "復号した列が元の列と一致するか検査する",
    "隣り合う run の値が異なること、長さの合計が元の大きさと一致することも検査する"
  ],
  "引数": {
    "data": "往復させる元の列",
    "label": "検査名に使う説明"
  },
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査を行うたびに更新する" },
  "エラー": {},
  "補足": ["空・単一要素・同じ値の連続・違う値の並びなどに使う"]
}
*/
template <typename T>
void round_trip_ok(const std::vector<T>& data, const std::string& label) {
    const auto runs = jp_rle::rle_encode(data);
    check_result(jp_rle::rle_decode(runs) == data, label + " 往復一致");

    // 隣り合う run の値は必ず異なる（連続は 1 つの run にまとまっている）
    bool adjacent_same = false;
    std::size_t total = 0;
    for (std::size_t i = 0; i < runs.size(); ++i) {
        total += runs[i].second;
        if (i > 0 && runs[i - 1].first == runs[i].first) {
            adjacent_same = true;
        }
    }
    check_result(!adjacent_same, label + " 隣接する run の値は異なる");
    check_result(total == data.size(), label + " 長さの合計");
}

/*
{
  "責務": { "test_round_trip": "往復一致を、空・単一要素・全部同じ・全部違う・乱数の列で検査する" },
  "処理": [
    "空の列を検査する",
    "単一要素を検査する",
    "全部同じ値の列を検査する",
    "全部違う値の列を検査する",
    "固定の種の乱数で作った列を、複数の長さで検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査を行うたびに更新する" },
  "エラー": {},
  "補足": ["乱数は固定の種を使うため、実行のたびに同じ列を検査する"]
}
*/
void test_round_trip() {
    // 空の列
    round_trip_ok(std::vector<char>{}, "empty");
    CHECK(jp_rle::rle_encode(std::vector<char>{}).empty());
    CHECK(jp_rle::rle_decode(std::vector<jp_rle::run<char>>{}).empty());

    // 単一要素
    round_trip_ok(std::vector<char>{'x'}, "single");

    // 全部同じ値
    round_trip_ok(std::vector<char>(100, 'a'), "all same");
    round_trip_ok(std::vector<std::uint8_t>(257, std::uint8_t{7}), "all same uint8");

    // 全部違う値
    round_trip_ok(std::vector<char>{'a', 'b', 'c', 'd', 'e'}, "all different");
    std::vector<std::uint8_t> bytes;
    for (int i = 0; i < 256; ++i) {
        bytes.push_back(static_cast<std::uint8_t>(i));
    }
    round_trip_ok(bytes, "all different uint8");

    // 固定の種の乱数（小さな値域で連続を多く作る）
    std::mt19937 engine(20261224U);
    std::uniform_int_distribution<int> dist(0, 3);
    for (std::size_t n : {1U, 2U, 3U, 10U, 64U, 129U, 1000U}) {
        std::vector<std::uint8_t> random_data(n);
        for (auto& v : random_data) {
            v = static_cast<std::uint8_t>(dist(engine));
        }
        round_trip_ok(random_data, "random n=" + std::to_string(n));
    }
}

/*
{
  "責務": { "test_known_results": "既知の符号化結果と照合する" },
  "処理": [
    "aaabccdddd を符号化し、（a,3）（b,1）（c,2）（d,4）になることを検査する",
    "uint8_t の列を符号化し、期待する run の列になることを検査する",
    "run の列を復号し、元の文字列になることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査を行うたびに更新する" },
  "エラー": {},
  "補足": ["期待する値は手で数えた結果を書いている"]
}
*/
void test_known_results() {
    const std::string text = "aaabccdddd";
    const std::vector<char> data(text.begin(), text.end());
    const std::vector<jp_rle::run<char>> expected = {{'a', 3}, {'b', 1}, {'c', 2}, {'d', 4}};
    CHECK(jp_rle::rle_encode(data) == expected);
    CHECK(jp_rle::rle_decode(expected) == data);

    const std::vector<std::uint8_t> bytes = {1, 1, 2, 2, 2, 0};
    const std::vector<jp_rle::run<std::uint8_t>> expected_bytes = {{1, 2}, {2, 3}, {0, 1}};
    CHECK(jp_rle::rle_encode(bytes) == expected_bytes);
    CHECK(jp_rle::rle_decode(expected_bytes) == bytes);
}

/*
{
  "責務": { "test_errors": "長さ 0 の run と、合計長の上限超えの例外を検査する" },
  "処理": [
    "長さ 0 の run を含む列の復号が std::invalid_argument を投げることを検査する",
    "長さ 0 の run が途中にあっても例外になることを検査する",
    "合計長が上限を超える列の復号が std::length_error を投げることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査を行うたびに更新する" },
  "エラー": {},
  "補足": ["上限超えの検査は、大きな領域を確保する前に例外になることも確かめる"]
}
*/
void test_errors() {
    const std::vector<jp_rle::run<char>> zero_only = {{'a', 0}};
    bool invalid_threw = false;
    try {
        (void)jp_rle::rle_decode(zero_only);
    } catch (const std::invalid_argument&) {
        invalid_threw = true;
    }
    CHECK(invalid_threw);

    const std::vector<jp_rle::run<char>> zero_middle = {{'a', 2}, {'b', 0}, {'c', 1}};
    bool zero_middle_threw = false;
    try {
        (void)jp_rle::rle_decode(zero_middle);
    } catch (const std::invalid_argument&) {
        zero_middle_threw = true;
    }
    CHECK(zero_middle_threw);

    const std::size_t max_size = std::numeric_limits<std::size_t>::max();
    const std::vector<jp_rle::run<char>> overflow = {{'a', max_size}, {'b', 1}};
    bool length_threw = false;
    try {
        (void)jp_rle::rle_decode(overflow);
    } catch (const std::length_error&) {
        length_threw = true;
    }
    CHECK(length_threw);
}

/*
{
  "責務": { "test_japanese_aliases": "日本語の別名が同名の関数と同じ結果になることを検査する" },
  "処理": [
    "ランレングス符号化の結果が rle_encode と一致することを検査する",
    "ランレングス復号の結果が rle_decode と一致することを検査する",
    "別名の往復で元の列に戻ることを検査する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "検査を行うたびに更新する" },
  "エラー": {},
  "補足": ["UTF-8 の識別子を使うため、ソースは UTF-8 で保存する"]
}
*/
void test_japanese_aliases() {
    const std::string text = "aaabccdddd";
    const std::vector<char> data(text.begin(), text.end());
    CHECK(jp_rle::ランレングス符号化(data) == jp_rle::rle_encode(data));

    const auto runs = jp_rle::rle_encode(data);
    CHECK(jp_rle::ランレングス復号(runs) == jp_rle::rle_decode(runs));
    CHECK(jp_rle::ランレングス復号(jp_rle::ランレングス符号化(data)) == data);

    const std::vector<char> empty;
    CHECK(jp_rle::ランレングス符号化(empty).empty());
}

}  // namespace

/*
{
  "責務": { "main": "テストを実行し、検査数と失敗数を表示して終了コードを返す" },
  "処理": [
    "往復一致・既知の結果・例外・日本語の別名の検査を順に実行する",
    "検査数と失敗数を表示する",
    "失敗が 0 なら 0、それ以外は 1 を返す"
  ],
  "引数": {},
  "戻り値": { "exit_code": "失敗が 0 なら 0、1 件以上なら 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
    test_round_trip();
    test_known_results();
    test_errors();
    test_japanese_aliases();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
