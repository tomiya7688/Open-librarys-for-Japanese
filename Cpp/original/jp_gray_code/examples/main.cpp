#include <cstdint>
#include <cstdio>

#include "jp_gray_code.hpp"

/*
{
  "責務": { "print_sequence": "0 から 7 までの値を、二進数とグレイ符号の対応として標準出力へ表示する" },
  "処理": [
    "n を 0 から 7 まで 1 ずつ進める",
    "to_gray(n) で符号を求め、二進数の値と並べて 1 行ずつ表示する",
    "from_gray で符号から元の値に戻し、一致するかを表示する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "標準出力": "二進数、グレイ符号、復号結果を表示する" },
  "エラー": {},
  "補足": ["隣り合う行のグレイ符号は、ビットが 1 つだけ異なる"]
}
*/
void print_sequence() {
  std::printf("n  gray  decoded\n");
  for (std::uint64_t n = 0; n < 8; ++n) {
    // n のグレイ符号
    const std::uint64_t code = jp_gray_code::to_gray(n);
    // 符号から復元した値
    const std::uint64_t decoded = jp_gray_code::from_gray(code);
    std::printf("%llu  %llu  %llu %s\n", static_cast<unsigned long long>(n),
                static_cast<unsigned long long>(code),
                static_cast<unsigned long long>(decoded),
                decoded == n ? "(一致)" : "(不一致)");
  }
}

/*
{
  "責務": { "main": "グレイ符号の例を表示する" },
  "処理": [
    "print_sequence で 0 から 7 までの対応を表示する",
    "日本語の別名 グレイ符号化 と グレイ復号 で、同じ値を変換して表示する"
  ],
  "引数": {},
  "戻り値": { "類型": "int", "意味": "正常終了なら 0" },
  "副作用": { "標準出力": "変換結果を表示する" },
  "エラー": {},
  "補足": ["例外は投げない関数だけを使う"]
}
*/
int main() {
  print_sequence();

  // 日本語の別名で変換する例
  // 変換する値
  const std::uint64_t value = 13U;
  std::printf("グレイ符号化(%llu) = %llu\n",
              static_cast<unsigned long long>(value),
              static_cast<unsigned long long>(jp_gray_code::グレイ符号化(value)));
  std::printf("グレイ復号(%llu) = %llu\n",
              static_cast<unsigned long long>(jp_gray_code::グレイ符号化(value)),
              static_cast<unsigned long long>(
                  jp_gray_code::グレイ復号(jp_gray_code::グレイ符号化(value))));
  return 0;
}
