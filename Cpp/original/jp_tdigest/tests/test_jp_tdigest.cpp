#include "jp_tdigest.hpp"

#include <cmath>
#include <cstddef>
#include <iostream>
#include <random>
#include <stdexcept>
#include <limits>
#include <vector>

namespace {

// 無限大の値
const double kInf = std::numeric_limits<double>::infinity();

// 検査の件数と失敗の件数
int g_checks = 0;
int g_failures = 0;

}  // namespace

// 条件を検査し、失敗したら場所と式を表示して失敗件数を増やす
#define CHECK(cond)                                                                 \
    do {                                                                            \
        ++g_checks;                                                                 \
        if (!(cond)) {                                                              \
            ++g_failures;                                                           \
            std::cerr << __FILE__ << ":" << __LINE__ << ": 失敗: " #cond "\n";     \
        }                                                                           \
    } while (0)

// 式が指定した例外を投げることを検査し、違えば失敗として数える
#define CHECK_THROWS_AS(expr, ex)                                                   \
    do {                                                                            \
        ++g_checks;                                                                 \
        bool caught_ = false;                                                       \
        try {                                                                       \
            static_cast<void>(expr);                                                \
        } catch (const ex&) {                                                       \
            caught_ = true;                                                         \
        } catch (...) {                                                             \
            caught_ = false;                                                        \
        }                                                                           \
        if (!caught_) {                                                             \
            ++g_failures;                                                           \
            std::cerr << __FILE__ << ":" << __LINE__ << ": 失敗: 例外なし: " #expr "\n"; \
        }                                                                           \
    } while (0)

namespace {

// 一様乱数の分位点が真の値に近いことを検査する（固定 seed）
void test_uniform_quantiles() {
    std::mt19937_64 rng(12345);
    std::uniform_real_distribution<double> dist(0.0, 1.0);
    jp_tdigest::tdigest digest(100.0);
    const std::size_t n = 100000;
    for (std::size_t i = 0; i < n; ++i) {
        digest.add(dist(rng));
    }
    CHECK(digest.count() == n);

    // 中央付近と裾の両方で、真の分位点（一様分布では q 自身）との誤差を検査する
    const double qs[] = {0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99};
    for (double q : qs) {
        const double est = digest.quantile(q);
        CHECK(std::fabs(est - q) < 0.01);
    }
    CHECK(std::fabs(digest.quantile(0.001) - 0.001) < 0.005);
    CHECK(std::fabs(digest.quantile(0.999) - 0.999) < 0.005);

    // 分位点は q に対して単調に増える
    double prev = digest.quantile(0.0);
    for (int i = 1; i <= 100; ++i) {
        const double cur = digest.quantile(i / 100.0);
        CHECK(cur >= prev);
        prev = cur;
    }

    // 重心の数は compression に比例した程度に抑えられる
    CHECK(digest.centroid_count() >= 1);
    CHECK(digest.centroid_count() <= 200);
}

// 負の値を含む一様分布でも、中央値が 0 付近になることを検査する
void test_negative_values() {
    std::mt19937_64 rng(777);
    std::uniform_real_distribution<double> dist(-10.0, 10.0);
    jp_tdigest::tdigest digest(200.0);
    for (int i = 0; i < 50000; ++i) {
        digest.add(dist(rng));
    }
    CHECK(std::fabs(digest.quantile(0.5)) < 0.3);
    CHECK(std::fabs(digest.quantile(0.1) - (-8.0)) < 0.3);
    CHECK(std::fabs(digest.quantile(0.9) - 8.0) < 0.3);
}

// 昇順に並んだ整数の列（1 から 1000）の分位点を検査する
void test_sorted_sequence() {
    jp_tdigest::tdigest digest(100.0);
    for (int i = 1; i <= 1000; ++i) {
        digest.add(static_cast<double>(i));
    }
    CHECK(digest.count() == 1000);
    CHECK(std::fabs(digest.quantile(0.5) - 500.5) < 5.0);
    CHECK(std::fabs(digest.quantile(0.99) - 990.0) < 5.0);
    CHECK(digest.quantile(0.0) == 1.0);
    CHECK(digest.quantile(1.0) == 1000.0);
}

// 値が1つだけのとき、どの分位点もその値になることを検査する
void test_single_value() {
    jp_tdigest::tdigest digest;
    digest.add(42.5);
    CHECK(digest.count() == 1);
    CHECK(std::fabs(digest.quantile(0.0) - 42.5) < 1e-12);
    CHECK(std::fabs(digest.quantile(0.5) - 42.5) < 1e-12);
    CHECK(std::fabs(digest.quantile(1.0) - 42.5) < 1e-12);
    CHECK(digest.centroid_count() == 1);
}

// 同じ値を繰り返し追加しても、分位点がその値のままであることを検査する
void test_repeated_value() {
    jp_tdigest::tdigest digest(50.0);
    for (int i = 0; i < 1000; ++i) {
        digest.add(3.5);
    }
    CHECK(digest.count() == 1000);
    CHECK(std::fabs(digest.quantile(0.01) - 3.5) < 1e-12);
    CHECK(std::fabs(digest.quantile(0.5) - 3.5) < 1e-12);
    CHECK(std::fabs(digest.quantile(0.99) - 3.5) < 1e-12);
}

// 値を追加していない要約では分位点を求められないことを検査する
void test_empty_quantile() {
    jp_tdigest::tdigest digest;
    CHECK_THROWS_AS(digest.quantile(0.5), std::logic_error);
    CHECK(digest.count() == 0);
}

// 不正な compression は std::invalid_argument になることを検査する
void test_invalid_compression() {
    CHECK_THROWS_AS(jp_tdigest::tdigest(0.0), std::invalid_argument);
    CHECK_THROWS_AS(jp_tdigest::tdigest(-5.0), std::invalid_argument);
    CHECK_THROWS_AS(jp_tdigest::tdigest(std::nan("")), std::invalid_argument);
    CHECK_THROWS_AS(jp_tdigest::tdigest(kInf), std::invalid_argument);
    // 境界値の 1 は有効
    jp_tdigest::tdigest digest(1.0);
    digest.add(1.0);
    CHECK(digest.quantile(0.5) == 1.0);
}

// NaN と無限大の値は追加を拒否し、拒否後も要約が壊れないことを検査する
void test_invalid_add() {
    jp_tdigest::tdigest digest;
    CHECK_THROWS_AS(digest.add(std::nan("")), std::invalid_argument);
    CHECK_THROWS_AS(digest.add(kInf), std::invalid_argument);
    CHECK_THROWS_AS(digest.add(-kInf), std::invalid_argument);
    CHECK(digest.count() == 0);
    digest.add(2.0);
    CHECK(digest.count() == 1);
}

// 範囲外または NaN の q は std::invalid_argument になることを検査する
void test_invalid_quantile() {
    jp_tdigest::tdigest digest;
    digest.add(1.0);
    CHECK_THROWS_AS(digest.quantile(-0.1), std::invalid_argument);
    CHECK_THROWS_AS(digest.quantile(1.1), std::invalid_argument);
    CHECK_THROWS_AS(digest.quantile(std::nan("")), std::invalid_argument);
    CHECK(digest.quantile(0.0) == 1.0);
    CHECK(digest.quantile(1.0) == 1.0);
}

// 大量の値を追加しても件数と重心の数が保たれることを検査する
void test_many_values() {
    std::mt19937_64 rng(99);
    std::normal_distribution<double> dist(0.0, 1.0);
    jp_tdigest::tdigest digest(100.0);
    const std::size_t n = 300000;
    for (std::size_t i = 0; i < n; ++i) {
        digest.add(dist(rng));
    }
    CHECK(digest.count() == n);
    CHECK(digest.centroid_count() <= 200);
    // 正規分布の中央値は 0、97.5 パーセンタイルは約 1.96
    CHECK(std::fabs(digest.quantile(0.5)) < 0.02);
    CHECK(std::fabs(digest.quantile(0.975) - 1.96) < 0.05);
}

}  // namespace

int main() {
    test_uniform_quantiles();
    test_negative_values();
    test_sorted_sequence();
    test_single_value();
    test_repeated_value();
    test_empty_quantile();
    test_invalid_compression();
    test_invalid_add();
    test_invalid_quantile();
    test_many_values();

    std::cout << "検査 " << g_checks << " 件, 失敗 " << g_failures << " 件\n";
    return g_failures == 0 ? 0 : 1;
}
