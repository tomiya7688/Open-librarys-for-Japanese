#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_aho_corasick.hpp"

/*
{
  "責務": "辞書語の一括検索の使い方を示す例を表示する",
  "処理": [
    "パターン集合からオートマトンを作る",
    "本文から全一致を求めて、開始位置（コードポイント単位）とパターン番号を表示する"
  ],
  "引数": {},
  "戻り値": "終了コード（0 は成功）",
  "副作用": {
    "標準出力": "一致の一覧を表示する"
  },
  "エラー": {
    "std::invalid_argument": "パターンか本文が不正なとき（この例では発生しません）"
  },
  "補足": []
}
*/
int main() {
  namespace aho = jp_aho_corasick;

  const std::vector<std::string> words = {"東京", "京都", "東京都"};
  aho::automaton ac(words);

  const std::string text = "東京都と京都";
  for (const aho::match &m : ac.find_all(text)) {
    std::printf("開始位置 %zu: %s\n", m.start, words[m.pattern].c_str());
  }
  return 0;
}
