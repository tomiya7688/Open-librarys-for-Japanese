#include <cstddef>
#include <cstdio>
#include <string>
#include <unordered_set>

#include "jp_hyperloglog.hpp"

/*
{
  "責務": { "main": "HyperLogLog で異なり数を近似し、正確な件数と並べて標準出力に表示する" },
  "処理": [
    "精度 12 のカウンタを作る",
    "同じ文字列を複数回含む 20000 件の列を作り、カウンタに追加する",
    "正確な異なり数を std::unordered_set で数える",
    "推定値と正確な件数を表示する"
  ],
  "引数": {},
  "戻り値": { "status": "正常終了時は 0" },
  "副作用": { "標準出力": "推定値と正確な件数を表示する" },
  "エラー": {},
  "補足": [
    "正確な件数は比較のためだけに数える。本番で使うときは HyperLogLog だけを使う",
    "同じ文字列を繰り返すため、推定値は正確な件数に近くなる"
  ]
}
*/
int main() {
  // 精度 12（レジスタ数 4096）のカウンタ
  jp_hyperloglog::hyperloglog counter(12);
  // 比較用の正確な集合
  std::unordered_set<std::string> exact;

  // 0 から 9999 までを 2 回ずつ、合計 20000 件追加する
  for (int round = 0; round < 2; ++round) {
    for (int i = 0; i < 10000; ++i) {
      const std::string word = "語-" + std::to_string(i);
      counter.add(word);
      exact.insert(word);
    }
  }

  std::printf("推定値: %.1f\n", counter.estimate());
  std::printf("正確な件数: %zu\n", exact.size());
  return 0;
}
