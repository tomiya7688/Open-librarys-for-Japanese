#include <iostream>

#include "binary_tree.hpp"

/*
{
  "責務": { "main": "二分探索木の挿入・検索・走査・削除の使い方を標準出力に示す" },
  "処理": [
    "9個の整数を挿入する",
    "contains と size の結果を表示する",
    "中間順で値を表示する",
    "8 を削除して、再び中間順で表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "各結果を表示する" }
}
*/
int main() {
    olj::BinarySearchTree<int> tree;

    // 木に9個の整数を挿入する
    for (int value : {8, 3, 10, 1, 6, 14, 4, 7, 13}) {
        tree.insert(value);
    }

    std::cout << "contains 7: " << tree.contains(7) << '\n';
    std::cout << "size: " << tree.size() << '\n';

    std::cout << "inorder: ";
    for (int value : tree.inorder()) {
        std::cout << value << ' ';
    }
    std::cout << '\n';

    tree.erase(8);

    std::cout << "after erase(8): ";
    for (int value : tree.inorder()) {
        std::cout << value << ' ';
    }
    std::cout << '\n';
}
