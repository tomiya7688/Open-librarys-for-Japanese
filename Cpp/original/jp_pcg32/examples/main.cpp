#include <cstdio>
#include <stdexcept>

#include "jp_pcg32.hpp"

/*
{
  "責務": { "print_samples": "生成器の値の例を、標準出力へ表示する" },
  "処理": [
    "pcg32 で生成器を作り、32 ビットの値を 5 個表示する",
    "bounded で 0 以上 6 未満の値を 10 個表示する",
    "日本語の別名（乱数生成・次の値・範囲内の値）でも同じ列が得られることを示す"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "標準出力": "取り出した値を表示する" },
  "エラー": {},
  "補足": ["同じ seed と stream からは毎回同じ列が出る"]
}
*/
int main() {
    jp_pcg32::pcg32 gen(42U, 54U);
    std::printf("next_u32:\n");
    for (int i = 0; i < 5; ++i) {
        std::printf("  %u\n", static_cast<unsigned>(gen.next_u32()));
    }

    std::printf("bounded(6):\n");
    for (int i = 0; i < 10; ++i) {
        std::printf("  %u\n", static_cast<unsigned>(gen.bounded(6U)));
    }

    // 日本語の別名で同じ seed と stream の列を取り出す
    jp_pcg32::pcg32 alias = jp_pcg32::乱数生成(42U, 54U);
    std::printf("次の値（別名）:\n");
    for (int i = 0; i < 5; ++i) {
        std::printf("  %u\n", static_cast<unsigned>(jp_pcg32::次の値(alias)));
    }

    // 範囲外の値を bounded に渡すと std::invalid_argument が投げられる
    try {
        (void)gen.bounded(0U);
    } catch (const std::invalid_argument&) {
        std::printf("bounded(0) は std::invalid_argument を投げる\n");
    }
    return 0;
}
