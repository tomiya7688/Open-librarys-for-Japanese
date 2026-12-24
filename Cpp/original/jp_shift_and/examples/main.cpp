#include <cstddef>
#include <cstdio>
#include <string_view>

#include "jp_shift_and.hpp"

/*
{
  "責務": { "print_matches": "本文からパターンを探し、一致位置を標準出力へ 1 行で表示する" },
  "処理": [
    "shift_and::find_all で一致する開始位置をすべて求める",
    "一致が無ければ「一致なし」と表示し、あれば位置をカンマ区切りで表示する"
  ],
  "引数": {
    "text": "検索される UTF-8 の本文",
    "pattern": "探す UTF-8 のパターン"
  },
  "戻り値": [],
  "副作用": { "標準出力": "本文・パターン・一致位置を表示する" },
  "エラー": {
    "std::invalid_argument": "パターンが不正なとき。この例では呼び出し側で捕まえない"
  },
  "補足": ["位置はバイトではなくコードポイント単位である"]
}
*/
void print_matches(std::string_view text, std::string_view pattern) {
  const auto hits = shift_and::find_all(text, pattern);
  std::printf("%.*s / %.*s : ", static_cast<int>(text.size()), text.data(),
              static_cast<int>(pattern.size()), pattern.data());
  if (hits.empty()) {
    std::printf("一致なし\n");
    return;
  }
  for (std::size_t i = 0; i < hits.size(); ++i) {
    if (i > 0) {
      std::printf(", ");
    }
    std::printf("%zu", hits[i]);
  }
  std::printf("\n");
}

/*
{
  "責務": { "main": "使用例を実行する" },
  "処理": [
    "ASCII・日本語・絵文字の本文で find_all と find_first を呼ぶ",
    "結果を標準出力へ表示する"
  ],
  "引数": {},
  "戻り値": "0（正常終了）",
  "副作用": { "標準出力": "使用例の結果を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
  print_matches("abcabc", "abc");
  print_matches("aaaa", "aa");
  print_matches("東京都東京都", "東京");
  print_matches("😀a😀", "😀");
  print_matches("abc", "d");

  const auto first = shift_and::find_first("東京都東京都", "都東");
  if (first.has_value()) {
    std::printf("最初の一致: %zu\n", *first);
  } else {
    std::printf("最初の一致: なし\n");
  }
  return 0;
}
