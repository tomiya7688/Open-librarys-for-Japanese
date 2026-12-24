#include "jp_cuckoo_filter.hpp"

#include <cstddef>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

// 検査件数と失敗件数を数える
int g_checks = 0;
int g_failures = 0;

// 条件を1件検査し、偽なら失敗として場所を表示する
#define JP_CF_CHECK(cond)                                                              \
    do {                                                                               \
        ++g_checks;                                                                    \
        if (!(cond)) {                                                                 \
            ++g_failures;                                                              \
            std::cerr << __FILE__ << ":" << __LINE__ << " 失敗: " #cond "\n";          \
        }                                                                              \
    } while (0)

// 例外が投げられることを1件検査する
#define JP_CF_CHECK_THROWS(stmt)                                                       \
    do {                                                                               \
        ++g_checks;                                                                    \
        bool thrown_ = false;                                                          \
        try {                                                                          \
            stmt;                                                                      \
        } catch (const std::invalid_argument&) {                                       \
            thrown_ = true;                                                            \
        }                                                                              \
        if (!thrown_) {                                                                \
            ++g_failures;                                                              \
            std::cerr << __FILE__ << ":" << __LINE__ << " 失敗: 例外が出ない " #stmt "\n"; \
        }                                                                              \
    } while (0)

// キー列を作る（prefix と番号から重ならない文字列を作る）
std::vector<std::string> make_keys(const std::string& prefix, std::size_t count) {
    std::vector<std::string> keys;
    keys.reserve(count);
    for (std::size_t i = 0; i < count; ++i) {
        keys.push_back(prefix + std::to_string(i));
    }
    return keys;
}

// 引数の不正を検査する
void test_invalid_arguments() {
    JP_CF_CHECK_THROWS(jp_cuckoo_filter::cuckoo_filter(0, 8, 0));
    JP_CF_CHECK_THROWS(jp_cuckoo_filter::cuckoo_filter(10, 0, 0));
    JP_CF_CHECK_THROWS(jp_cuckoo_filter::cuckoo_filter(10, 17, 0));
    JP_CF_CHECK_THROWS(jp_cuckoo_filter::cuckoo_filter(std::size_t{1} << 41, 8, 0));
}

// 容量から決まる枠数と指紋の長さを検査する
void test_shape() {
    jp_cuckoo_filter::cuckoo_filter f(1000, 12, 7);
    JP_CF_CHECK(f.slot_count() >= 1000);
    JP_CF_CHECK(f.slot_count() % 4 == 0);
    JP_CF_CHECK(f.fingerprint_bits() == 12);
    JP_CF_CHECK(f.size() == 0);

    jp_cuckoo_filter::cuckoo_filter small(1, 1, 0);
    JP_CF_CHECK(small.slot_count() == 4);
    JP_CF_CHECK(small.fingerprint_bits() == 1);
}

// 追加した要素が必ず contains で真になり、偽陰性がないことを検査する
void test_no_false_negatives() {
    const auto keys = make_keys("key-", 900);
    jp_cuckoo_filter::cuckoo_filter f(1000, 8, 42);
    bool all_inserted = true;
    for (const auto& k : keys) {
        all_inserted = f.insert(k) && all_inserted;
    }
    JP_CF_CHECK(all_inserted);
    JP_CF_CHECK(f.size() == keys.size());

    bool all_found = true;
    for (const auto& k : keys) {
        all_found = f.contains(k) && all_found;
    }
    JP_CF_CHECK(all_found);
}

// 削除後に contains が偽になり、件数が戻ることを検査する
void test_erase() {
    const auto keys = make_keys("erase-", 500);
    jp_cuckoo_filter::cuckoo_filter f(1000, 16, 1);
    for (const auto& k : keys) {
        JP_CF_CHECK(f.insert(k));
    }
    bool all_erased = true;
    for (const auto& k : keys) {
        all_erased = f.erase(k) && all_erased;
    }
    JP_CF_CHECK(all_erased);
    JP_CF_CHECK(f.size() == 0);

    bool none_found = true;
    for (const auto& k : keys) {
        none_found = !f.contains(k) && none_found;
    }
    JP_CF_CHECK(none_found);

    // 入れていないキーの削除は false になる（空のフィルタなので確実）
    JP_CF_CHECK(!f.erase("never-inserted"));
}

// 同じキーを2回入れた時は、削除も1回ずつになることを検査する
void test_duplicate_insert() {
    jp_cuckoo_filter::cuckoo_filter f(100, 8, 3);
    JP_CF_CHECK(f.insert("same"));
    JP_CF_CHECK(f.insert("same"));
    JP_CF_CHECK(f.size() == 2);
    JP_CF_CHECK(f.erase("same"));
    JP_CF_CHECK(f.size() == 1);
    JP_CF_CHECK(f.contains("same"));
    JP_CF_CHECK(f.erase("same"));
    JP_CF_CHECK(!f.contains("same"));
}

// 満杯で insert が false になっても、既存の要素が失われないことを検査する
void test_full_insert_keeps_existing() {
    // 容量 4（1 バケット 4 枠）なので、5 件目で必ず満杯になる
    jp_cuckoo_filter::cuckoo_filter tiny(4, 8, 0);
    const auto keys = make_keys("tiny-", 5);
    std::vector<std::string> stored;
    bool rejected = false;
    for (const auto& k : keys) {
        if (tiny.insert(k)) {
            stored.push_back(k);
        } else {
            rejected = true;
        }
    }
    JP_CF_CHECK(rejected);
    JP_CF_CHECK(tiny.size() == stored.size());
    bool all_kept = true;
    for (const auto& k : stored) {
        all_kept = tiny.contains(k) && all_kept;
    }
    JP_CF_CHECK(all_kept);

    // 大きめの表でも、失敗した時に既存の要素が残ることを検査する
    jp_cuckoo_filter::cuckoo_filter filled(256, 16, 9);
    const auto many = make_keys("fill-", 1000);
    std::vector<std::string> ok;
    for (const auto& k : many) {
        if (filled.insert(k)) {
            ok.push_back(k);
        }
    }
    JP_CF_CHECK(ok.size() < many.size());
    JP_CF_CHECK(filled.size() == ok.size());
    bool kept = true;
    for (const auto& k : ok) {
        kept = filled.contains(k) && kept;
    }
    JP_CF_CHECK(kept);
}

// 固定 seed で偽陽性率が目安の範囲に入ることを検査する
void test_false_positive_rate() {
    // 8 ビットの指紋は、理論上の目安で数％以下になる
    {
        jp_cuckoo_filter::cuckoo_filter f(10000, 8, 2024);
        for (const auto& k : make_keys("in-", 5000)) {
            JP_CF_CHECK(f.insert(k));
        }
        const auto outs = make_keys("out-", 20000);
        std::size_t hits = 0;
        for (const auto& k : outs) {
            if (f.contains(k)) {
                ++hits;
            }
        }
        const double rate = static_cast<double>(hits) / static_cast<double>(outs.size());
        JP_CF_CHECK(rate <= 0.05);
    }
    // 16 ビットの指紋は、偽陽性率が 0.1％ 未満になる
    {
        jp_cuckoo_filter::cuckoo_filter f(10000, 16, 2024);
        for (const auto& k : make_keys("in-", 5000)) {
            JP_CF_CHECK(f.insert(k));
        }
        const auto outs = make_keys("out-", 20000);
        std::size_t hits = 0;
        for (const auto& k : outs) {
            if (f.contains(k)) {
                ++hits;
            }
        }
        const double rate = static_cast<double>(hits) / static_cast<double>(outs.size());
        JP_CF_CHECK(rate < 0.001);
    }
}

// 指紋の長さ 1〜16 のすべてで、偽陰性がないことを検査する
void test_all_fingerprint_widths() {
    for (unsigned bits = 1; bits <= 16; ++bits) {
        jp_cuckoo_filter::cuckoo_filter f(1000, bits, 5);
        const auto keys = make_keys("w-", 3);
        bool ok = true;
        for (const auto& k : keys) {
            ok = f.insert(k) && ok;
        }
        for (const auto& k : keys) {
            ok = f.contains(k) && ok;
        }
        JP_CF_CHECK(ok);
    }
}

}  // namespace

int main() {
    test_invalid_arguments();
    test_shape();
    test_no_false_negatives();
    test_erase();
    test_duplicate_insert();
    test_full_insert_keeps_existing();
    test_false_positive_rate();
    test_all_fingerprint_widths();

    std::cout << "検査件数: " << g_checks << "\n";
    std::cout << "失敗件数: " << g_failures << "\n";
    return g_failures == 0 ? 0 : 1;
}
