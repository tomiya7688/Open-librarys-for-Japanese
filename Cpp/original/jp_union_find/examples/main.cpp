#include <cstddef>
#include <cstdio>

#include "jp_union_find.hpp"

/*
{
  "責務": { "print_groups": "要素を併合し、各要素の代表元と群の数を標準出力へ表示する" },
  "処理": [
    "jp_union_find::union_find で 6 要素の集合を作る",
    "いくつかの組を併合し、併合の結果を表示する",
    "同一判定と群の数を表示する"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": { "標準出力": "併合の結果と群の数を表示する" },
  "エラー": {},
  "補足": ["要素は 0 から 5 の番号で表す"]
}
*/
int main() {
    namespace uf_lib = jp_union_find;

    uf_lib::union_find uf(6);
    std::printf("初期の群の数: %zu\n", uf.group_count());

    // 0-1、2-3 を併合し、1-3 で二つの群をまとめる。0-2 は既に同じ群なので併合は起きない
    std::printf("unite(0, 1): %s\n", uf.unite(0, 1) ? "併合" : "既に同じ群");
    std::printf("unite(2, 3): %s\n", uf.unite(2, 3) ? "併合" : "既に同じ群");
    std::printf("unite(1, 3): %s\n", uf.unite(1, 3) ? "併合" : "既に同じ群");
    std::printf("unite(0, 2): %s\n", uf.unite(0, 2) ? "併合" : "既に同じ群");

    std::printf("same(0, 3): %s\n", uf.same(0, 3) ? "yes" : "no");
    std::printf("same(0, 4): %s\n", uf.same(0, 4) ? "yes" : "no");
    std::printf("群の数: %zu\n", uf.group_count());
    return 0;
}
