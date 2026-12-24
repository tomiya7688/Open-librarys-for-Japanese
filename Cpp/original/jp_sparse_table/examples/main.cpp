#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_sparse_table.hpp"

/*
{
  "責務": { "print_range_mins": "数値の列で区間最小をいくつか問い合わせ、標準出力へ表示する" },
  "処理": [
    "jp_sparse_table::sparse_table で前計算の表を作る",
    "いくつかの区間で range_min を呼び、結果を 1 行ずつ表示する"
  ],
  "引数": {
    "values": "区間最小を問い合わせる数値の列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "列と区間ごとの最小値を表示する" },
  "エラー": {},
  "補足": ["問い合わせのたびに区間の範囲を検査するため、範囲外の区間は例外になる"]
}
*/
void print_range_mins(const std::vector<int>& values) {
    // 前計算した区間最小の表
    const jp_sparse_table::sparse_table<int> table(values);
    std::printf("列の大きさ: %zu\n", table.size());
    const std::size_t pairs[][2] = {{0, 0}, {0, 2}, {1, 4}, {3, 5}};
    for (const auto& pair : pairs) {
        std::printf("区間 [%zu, %zu] の最小: %d\n", pair[0], pair[1], table.range_min(pair[0], pair[1]));
    }
}

/*
{
  "責務": { "print_japanese_alias": "日本語の別名（構築・区間最小）の使い方を標準出力へ表示する" },
  "処理": [
    "構築 で文字列の列の表を作る",
    "区間最小 で辞書順に最小の文字列を求め、表示する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "標準出力": "辞書順の最小の文字列を表示する" },
  "エラー": {},
  "補足": ["文字列の比較は、バイト列の辞書順になる"]
}
*/
void print_japanese_alias() {
    const std::vector<std::string> words = {"東京", "大阪", "京都", "札幌"};
    const auto table = jp_sparse_table::構築(words);
    std::printf("区間 [0, 3] の最小: %s\n", table.区間最小(0, 3).c_str());
}

int main() {
    print_range_mins({5, 2, 8, 1, 9, 3});
    print_japanese_alias();
    return 0;
}
