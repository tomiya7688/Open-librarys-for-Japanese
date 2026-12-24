#include "jp_cuckoo_filter.hpp"

#include <iostream>
#include <string>

// 使い方の例を表示する（追加・判定・削除の流れ）
int main() {
    // 容量 1000、指紋 12 ビット、seed 1 のフィルタを作る
    jp_cuckoo_filter::cuckoo_filter filter(1000, 12, 1);

    // 追加する
    const std::string user = "利用者-A";
    if (!filter.insert(user)) {
        std::cerr << "満杯で追加できませんでした\n";
        return 1;
    }

    // 判定する（追加済みなら必ず true）
    std::cout << user << " は含まれる: " << (filter.contains(user) ? "はい" : "いいえ") << "\n";

    // 削除する
    filter.erase(user);
    std::cout << "削除後に含まれる: " << (filter.contains(user) ? "はい（偽陽性の可能性）" : "いいえ") << "\n";
    std::cout << "件数: " << filter.size() << "\n";
    return 0;
}
