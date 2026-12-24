#include <cstddef>
#include <cstdio>
#include <deque>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <type_traits>

#include "jp_ring_buffer.hpp"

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
  "例外": {},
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
  "責務": { "test_fifo_order": "値が入れた順に取り出されること（FIFO）を検査する" },
  "処理": [
    "3 個を push し、pop の結果が入れた順と一致することを確かめる",
    "取り出した後に新しい値を入れても、順序が保たれることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を増やす" },
  "例外": {},
  "補足": []
}
*/
void test_fifo_order() {
    jp_ring_buffer::ring_buffer<int> rb(3);
    CHECK(rb.push(10));
    CHECK(rb.push(20));
    CHECK(rb.push(30));
    CHECK(rb.size() == 3);

    std::optional<int> a = rb.pop();
    CHECK(a.has_value() && *a == 10);
    CHECK(rb.push(40));
    std::optional<int> b = rb.pop();
    CHECK(b.has_value() && *b == 20);
    std::optional<int> c = rb.pop();
    CHECK(c.has_value() && *c == 30);
    std::optional<int> d = rb.pop();
    CHECK(d.has_value() && *d == 40);
    CHECK(rb.empty());
}

/*
{
  "責務": { "test_full_and_empty": "満杯での push の false と値の不変、空での pop の nullopt を検査する" },
  "処理": [
    "容量ちょうどまで push し、次の push が false を返すことを確かめる",
    "false になった push の値が中に入らず、先頭と要素数が変わらないことを確かめる",
    "空にしてから pop が nullopt を返すことを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を増やす" },
  "例外": {},
  "補足": []
}
*/
void test_full_and_empty() {
    jp_ring_buffer::ring_buffer<int> rb(2);
    CHECK(rb.empty());
    CHECK(!rb.full());
    CHECK(!rb.pop().has_value());

    CHECK(rb.push(1));
    CHECK(rb.push(2));
    CHECK(rb.full());
    CHECK(!rb.empty());

    const int rejected = 99;
    CHECK(!rb.push(rejected));
    CHECK(!rb.push(rejected));
    CHECK(rb.size() == 2);
    CHECK(rb.full());

    std::optional<int> first = rb.pop();
    CHECK(first.has_value() && *first == 1);
    std::optional<int> second = rb.pop();
    CHECK(second.has_value() && *second == 2);
    CHECK(!rb.pop().has_value());
    CHECK(rb.empty());
    CHECK(rb.size() == 0);
    CHECK(rb.capacity() == 2);
}

/*
{
  "責務": { "test_wrap_around": "折り返しをまたいだ往復で順序と個数が保たれることを検査する" },
  "処理": [
    "容量 3 の循環バッファを、先頭が末尾側へ進むまで push と pop を繰り返す",
    "各 pop の値が期待する順と一致することを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を増やす" },
  "例外": {},
  "補足": []
}
*/
void test_wrap_around() {
    jp_ring_buffer::ring_buffer<int> rb(3);
    bool ok = true;
    // 先頭の添字を何周も回し、内部の折り返しを何度も通る
    for (int round = 0; round < 10; ++round) {
        for (int k = 0; k < 3; ++k) {
            ok = ok && rb.push(round * 3 + k);
        }
        ok = ok && rb.full() && !rb.push(-1);
        for (int k = 0; k < 3; ++k) {
            std::optional<int> v = rb.pop();
            ok = ok && v.has_value() && *v == round * 3 + k;
        }
        ok = ok && rb.empty();
    }
    CHECK(ok);
}

/*
{
  "責務": { "test_random_matches_deque": "乱数の push・pop の列が std::deque の結果と一致することを検査する" },
  "処理": [
    "固定 seed の乱数で、push と pop のどちらを行うかを 1 回ごとに半々で選び、合計 10 万回行う",
    "同じ操作を std::deque にも行い、戻り値・要素数・満杯と空の判定を毎回比べる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を 1 増やす" },
  "例外": {},
  "補足": ["容量を 7 と小さくし、折り返しと満杯・空の両方を多く通す"]
}
*/
void test_random_matches_deque() {
    constexpr std::size_t kCapacity = 7;
    constexpr int kOperations = 100000;
    jp_ring_buffer::ring_buffer<int> rb(kCapacity);
    std::deque<int> ref;
    std::mt19937 rng(20261224U);
    std::uniform_int_distribution<int> pick(0, 1);
    std::uniform_int_distribution<int> value(-1000000, 1000000);
    bool same = true;
    for (int i = 0; i < kOperations && same; ++i) {
        if (pick(rng) == 0) {
            const int v = value(rng);
            const bool expect = ref.size() < kCapacity;
            if (expect) {
                ref.push_back(v);
            }
            if (rb.push(v) != expect) {
                same = false;
            }
        } else {
            std::optional<int> got = rb.pop();
            if (ref.empty()) {
                if (got.has_value()) {
                    same = false;
                }
            } else {
                if (!got.has_value() || *got != ref.front()) {
                    same = false;
                }
                ref.pop_front();
            }
        }
        if (rb.size() != ref.size() || rb.full() != (ref.size() == kCapacity) || rb.empty() != ref.empty()) {
            same = false;
        }
    }
    check_result(same, "10 万回の push・pop が std::deque と一致する");
}

/*
{
  "責務": { "test_capacity_zero": "容量 0 の構築が std::invalid_argument を投げることを検査する" },
  "処理": [
    "容量 0 で構築し、std::invalid_argument が投げられることを確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を増やす" },
  "例外": {},
  "補足": []
}
*/
void test_capacity_zero() {
    bool thrown = false;
    try {
        jp_ring_buffer::ring_buffer<int> rb(0);
    } catch (const std::invalid_argument&) {
        thrown = true;
    }
    CHECK(thrown);
}

/*
{
  "責務": { "test_japanese_alias": "循環バッファ が ring_buffer と同じ型を指し、動作も同じことを検査する" },
  "処理": [
    "循環バッファ<int> と ring_buffer<int> が同じ型であることを確かめる",
    "循環バッファ<int> で push と pop の動作を確かめる"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "検査カウンタ": "check_result を通じて検査数を増やす" },
  "例外": {},
  "補足": ["型比較の式はマクロ引数にカンマを含むため、変数に入れてから検査する"]
}
*/
void test_japanese_alias() {
    constexpr bool same_type = std::is_same<jp_ring_buffer::循環バッファ<int>, jp_ring_buffer::ring_buffer<int>>::value;
    CHECK(same_type);

    jp_ring_buffer::循環バッファ<int> buf(2);
    CHECK(buf.capacity() == 2);
    CHECK(buf.push(5));
    CHECK(buf.size() == 1);
    std::optional<int> v = buf.pop();
    CHECK(v.has_value() && *v == 5);
}

}  // namespace

/*
{
  "責務": { "main": "jp_ring_buffer ライブラリの検査を全部実行し、結果を表示する" },
  "処理": [
    "FIFO、満杯と空、折り返し、乱数と std::deque の比較、容量 0 の例外、日本語の別名の検査を順に実行する",
    "検査数と失敗数を表示し、失敗があれば 1 を返す"
  ],
  "引数": {},
  "戻り値": { "status": "全部成功なら 0、失敗が 1 つでもあれば 1" },
  "副作用": { "標準出力": "検査数と失敗数を表示する", "標準エラー": "失敗した検査名を表示する" },
  "例外": {},
  "補足": []
}
*/
int main() {
    test_fifo_order();
    test_full_and_empty();
    test_wrap_around();
    test_random_matches_deque();
    test_capacity_zero();
    test_japanese_alias();
    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
