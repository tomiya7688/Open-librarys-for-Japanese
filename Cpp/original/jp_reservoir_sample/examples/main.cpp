#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_reservoir_sample.hpp"

/*
{
  "責務": { "print_sample": "標本の要素を、1 行に並べて標準出力へ表示する" },
  "処理": [
    "標本の要素をカンマ区切りで並べる",
    "件数と合わせて 1 行に表示する"
  ],
  "引数": {
    "sample": "表示する標本"
  },
  "戻り値": [],
  "副作用": { "標準出力": "標本の内容と件数を表示する" },
  "エラー": {},
  "補足": ["表示に使う値は int とする"]
}
*/
void print_sample(const std::vector<int> &sample) {
  std::printf("sample (%zu): ", sample.size());
  for (std::size_t i = 0; i < sample.size(); ++i) {
    if (i > 0) {
      std::printf(", ");
    }
    std::printf("%d", sample[i]);
  }
  std::printf("\n");
}

/*
{
  "責務": { "main": "1 から 20 までの列から 5 件を抽出し、結果を表示する" },
  "処理": [
    "k=5、種 2026 のサンプラーを作る",
    "1 から 20 までを順に offer する",
    "標本を表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "常に 0" },
  "副作用": { "標準出力": "抽出した標本を表示する" },
  "エラー": {},
  "補足": ["同じ種なら、毎回同じ標本になる"]
}
*/
int main() {
  jp_reservoir_sample::reservoir_sampler<int> sampler(5, 2026);
  for (int i = 1; i <= 20; ++i) {
    sampler.offer(i);
  }
  print_sample(sampler.sample());
  return 0;
}
