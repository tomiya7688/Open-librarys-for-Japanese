#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_radix_sort.hpp"

/*
{
  "責務": { "print_sorted": "基数ソートで並べた値を、標準出力へ 1 行ずつ表示する" },
  "処理": [
    "radix_sort で values を昇順に並べた新しい列を作る",
    "並べた結果を 1 行に 1 つずつ表示する"
  ],
  "引数": {
    "values": "並べ替える値の列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "並べ替えた値を 1 行に 1 つずつ表示する" },
  "エラー": {},
  "補足": ["日本語の別名 基数ソート でも同じ結果が得られる"]
}
*/
void print_sorted(const std::vector<std::uint32_t>& values) {
    // 元の列は変えず、並べ替えた新しい列を受け取る
    const std::vector<std::uint32_t> sorted = jp_radix_sort::radix_sort(values);
    for (const std::uint32_t v : sorted) {
        std::printf("%u\n", static_cast<unsigned int>(v));
    }
}

int main() {
    print_sorted({170U, 45U, 75U, 90U, 802U, 24U, 2U, 66U});
    std::printf("---\n");
    print_sorted({0xFFFFFFFFU, 0U, 256U, 255U});
    return 0;
}
