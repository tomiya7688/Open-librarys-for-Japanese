#include "jp_tdigest.hpp"

#include <cstddef>
#include <iostream>
#include <random>

// 例: 対数正規分布に従う擬似的なレイテンシーを追加し、中央値と裾の分位点を表示する
int main() {
    // 固定 seed にして、実行ごとに同じ結果になるようにする
    std::mt19937_64 rng(2026);
    std::lognormal_distribution<double> latency(3.0, 0.5);

    jp_tdigest::tdigest digest(100.0);
    const std::size_t n = 200000;
    for (std::size_t i = 0; i < n; ++i) {
        digest.add(latency(rng));
    }

    std::cout << "件数: " << digest.count() << "\n";
    std::cout << "重心の数: " << digest.centroid_count() << "\n";
    std::cout << "中央値 (p50): " << digest.quantile(0.50) << "\n";
    std::cout << "p90: " << digest.quantile(0.90) << "\n";
    std::cout << "p99: " << digest.quantile(0.99) << "\n";
    return 0;
}
