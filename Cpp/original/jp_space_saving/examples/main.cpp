#include <cstddef>
#include <cstdio>
#include <string>

#include "jp_space_saving.hpp"

/*
{
  "責務": { "main": "日本語の語の列を Space-Saving 法で数え、上位の語を表示する" },
  "処理": [
    "容量 3 の集計器を作る",
    "語の列を順に追加する",
    "上位 3 件を、推定回数つきで 1 行ずつ表示する"
  ],
  "引数": {},
  "戻り値": { "status": "正常終了なら 0" },
  "副作用": { "標準出力": "上位の語と推定回数を表示する" },
  "エラー": {},
  "補足": ["語の列は例示のための固定の配列で、形態素解析は使わない"]
}
*/
int main() {
  // 容量 3 なので、登録できる語は 3 種類までになる
  jp_space_saving::space_saving<std::string> ss(3);

  // 例示の語の列（空白で区切った語を手で並べたもの）
  const char* words[] = {"東京", "大阪", "東京", "名古屋", "東京", "大阪", "福岡", "東京", "大阪", "札幌"};
  for (const char* w : words) {
    ss.add(w);
  }

  // 上位 3 件を、推定回数の多い順に表示する
  for (const auto& entry : ss.top(3)) {
    std::printf("%s : %zu\n", entry.first.c_str(), entry.second);
  }
  return 0;
}
