#include <cstddef>
#include <cstdio>
#include <vector>

#include "jp_bit_rank.hpp"

/*
{
  "責務": { "print_rank_select": "ビット列の rank と select の例を、標準出力へ表示する" },
  "処理": [
    "jp_bit_rank::bit_rank でビット列の補助表を作る",
    "位置 0 から長さまでの rank1 を 1 行ずつ表示する",
    "1 の順番ごとの select1 を表示する"
  ],
  "引数": {
    "bits": "対象のビット列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "rank1 と select1 の結果を表示する" },
  "エラー": {},
  "補足": ["日本語の別名（構築・一の個数・k番目の一）でも同じ結果が得られる"]
}
*/
void print_rank_select(const std::vector<bool>& bits) {
    // ビット列の補助表（ブロック単位の 1 の個数の累積）
    const jp_bit_rank::bit_rank rank = jp_bit_rank::構築(bits);
    std::printf("size: %zu, ones: %zu\n", rank.size(), rank.ones());
    for (std::size_t i = 0; i <= bits.size(); ++i) {
        std::printf("rank1(%zu) = %zu\n", i, jp_bit_rank::一の個数(rank, i));
    }
    for (std::size_t k = 0; k < rank.ones(); ++k) {
        std::printf("select1(%zu) = %zu\n", k, jp_bit_rank::k番目の一(rank, k));
    }
}

int main() {
    print_rank_select({true, false, true, true, false, false, true});
    return 0;
}
