#include <cstdint>
#include <cstdio>
#include <utility>

#include "jp_morton.hpp"

/*
{
  "責務": { "main": "モートン符号の使い方を示す例を表示する" },
  "処理": [
    "座標を morton_encode2 で符号にして表示する",
    "符号を morton_decode2 で座標に戻して表示する",
    "日本語の別名で同じ結果が得られることを表示する"
  ],
  "引数": {},
  "戻り値": {
    "終了コード": "正常終了なら 0"
  },
  "副作用": {
    "標準出力": "符号と座標を表示する"
  },
  "エラー": {},
  "補足": ["例外は投げない"]
}
*/
int main() {
    const std::uint32_t xs[] = {0u, 1u, 1u, 3u, 0xFFFFFFFFu};
    const std::uint32_t ys[] = {0u, 0u, 1u, 5u, 0xFFFFFFFFu};

    for (int i = 0; i < 5; ++i) {
        const std::uint64_t code = morton_encode2(xs[i], ys[i]);
        const std::pair<std::uint32_t, std::uint32_t> p = morton_decode2(code);
        std::printf("(%u, %u) -> %llu -> (%u, %u)\n",
                    static_cast<unsigned>(xs[i]), static_cast<unsigned>(ys[i]),
                    static_cast<unsigned long long>(code),
                    static_cast<unsigned>(p.first), static_cast<unsigned>(p.second));
    }

    // 日本語の別名も同じ結果になる
    const std::uint64_t code = モートン符号化2(3u, 5u);
    const std::pair<std::uint32_t, std::uint32_t> p = モートン復号2(code);
    std::printf("モートン符号化2(3, 5) = %llu, モートン復号2 = (%u, %u)\n",
                static_cast<unsigned long long>(code),
                static_cast<unsigned>(p.first), static_cast<unsigned>(p.second));
    return 0;
}
