#include <cstdio>
#include <cstddef>

#include "jp_manuscript.hpp"

/*
{
  "責務": { "print_sheet_info": "字数から枚数・行数・最後の 1 枚の字数を標準出力に表示する" },
  "処理": [
    "400 字詰め原稿用紙の枚数・残りの字数を求めて表示する",
    "1 枚の行数を求めて表示する"
  ],
  "引数": {
    "chars": "原稿の字数"
  },
  "戻り値": [],
  "副作用": { "標準出力": "枚数・残りの字数・行数を表示する" },
  "エラー": {},
  "補足": ["per_sheet と per_line は既定値（400 字詰め、1 行 20 字）を使う"]
}
*/
void print_sheet_info(std::size_t chars) {
    namespace jm = jp_manuscript;
    // 枚数と最後の 1 枚の字数
    std::printf("%zu 字: %zu 枚（最後の 1 枚は %zu 字）\n",
                chars, jm::sheets_for(chars), jm::remainder_for(chars));
}

/*
{
  "責務": { "main": "原稿用紙の換算の使用例を標準出力に表示する" },
  "処理": [
    "0 字、1 字、400 字、401 字の換算を表示する",
    "字数と 1 行の字数を指定した換算を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "換算の結果を表示する" },
  "エラー": {},
  "補足": ["per_sheet や per_line に 0 を渡すと std::invalid_argument が投げられる"]
}
*/
int main() {
    namespace jm = jp_manuscript;

    print_sheet_info(0);
    print_sheet_info(1);
    print_sheet_info(400);
    print_sheet_info(401);

    // 1 枚の中の行数（400 字詰めは 20 行が満杯）
    std::printf("lines_for(400) = %zu\n", jm::lines_for(400));
    // 字数 21 を 1 行 10 字で割る（3 行）
    std::printf("lines_for(21, 10) = %zu\n", jm::lines_for(21, 10));
    return 0;
}
