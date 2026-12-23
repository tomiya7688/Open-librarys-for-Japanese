#include <cstddef>
#include <cstdio>

#include "jp_fenwick.hpp"

/*
{
  "責務": { "print_prefix_sums": "数値列の加算と先頭の和・区間和を、標準出力へ表示する" },
  "処理": [
    "要素数 6 の木を作る",
    "位置 0 から 4 へ値を加える",
    "先頭の和と区間和を、英語の名前と日本語の別名で 1 行ずつ表示する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "標準出力": "和の結果を表示する" },
  "エラー": {},
  "補足": ["日本語の別名は、英語の名前と同じ結果を返す"]
}
*/
void print_prefix_sums() {
    jp_fenwick::fenwick_tree tree = jp_fenwick::構築(6);
    const long long values[] = {3, 1, 4, 1, 5};
    for (std::size_t i = 0; i < 5; ++i) {
        tree.add(i, values[i]);
    }
    std::printf("prefix_sum(2) = %lld\n", tree.prefix_sum(2));
    std::printf("先頭の和(2) = %lld\n", jp_fenwick::先頭の和(tree, 2));
    std::printf("range_sum(1, 3) = %lld\n", tree.range_sum(1, 3));
    std::printf("区間和(1, 3) = %lld\n", jp_fenwick::区間和(tree, 1, 3));
    // 位置 3 に -1 を加えてから、全体の和を表示する
    jp_fenwick::加算(tree, 3, -1);
    std::printf("range_sum(0, 4) = %lld\n", tree.range_sum(0, 4));
}

int main() {
    print_prefix_sums();
    return 0;
}
