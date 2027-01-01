#include <cstddef>
#include <cstdint>
#include <cstdio>

#include "jp_xorshift64.hpp"

/*
{
  "責務": { "print_sequence": "seed から先頭の数個の値を取り出し、標準出力へ表示する" },
  "処理": [
    "seed から xorshift64 を作る",
    "next_u64 を count 回呼び、1 行ずつ 16 進数で表示する"
  ],
  "引数": {
    "seed": "乱数生成器の seed（0 を渡すと既定値に補正される）",
    "count": "表示する個数"
  },
  "戻り値": [],
  "副作用": { "標準出力": "取り出した値を表示する" },
  "エラー": {},
  "補足": ["同じ seed なら毎回同じ系列が表示される"]
}
*/
void print_sequence(std::uint64_t seed, std::size_t count) {
    jp_xorshift64::xorshift64 gen(seed);
    std::printf("seed %llu:\n", static_cast<unsigned long long>(seed));
    for (std::size_t i = 0; i < count; ++i) {
        std::printf("  %016llx\n", static_cast<unsigned long long>(gen.next_u64()));
    }
}

/*
{
  "責務": { "main": "xorshift64 の使い方の例を標準出力へ表示する" },
  "処理": [
    "seed 1 と seed 0 の先頭 4 個の値を表示する",
    "日本語の別名 シフトXOR乱数64 で同じ系列が得られることを表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "例の結果を表示する" },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
int main() {
    print_sequence(1, 4);
    print_sequence(0, 4);

    // 日本語の別名でも同じ系列が得られる
    jp_xorshift64::シフトXOR乱数64 gen(1);
    std::printf("alias first: %016llx\n", static_cast<unsigned long long>(gen.next_u64()));
    return 0;
}
