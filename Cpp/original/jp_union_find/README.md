# jp_union_find

C++17 で使える、素集合データ構造（Union-Find）の小さなヘッダライブラリです。経路圧縮と union by size で実装しています。要素を群に分け、群の併合と同一群の判定を、ほぼ一定の時間で行います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-union-find の設計書](../../../docs/libraries/jp-union-find.md) を正本とします。

## できること

- 要素数 n の集合を作る: `jp_union_find::union_find uf(n)`
- 要素の代表元を返す: `uf.find(x)`
- 二つの要素の群を併合する: `uf.unite(a, b)`（併合が起きたら `true`）
- 二つの要素が同じ群かを判定する: `uf.same(a, b)`
- 群の数を返す: `uf.group_count()`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_union_find.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_union_find.hpp"

#include <cstddef>

int main() {
    namespace uf_lib = jp_union_find;

    uf_lib::union_find uf(6);     // 0 から 5 の要素、群は 6 つ
    uf.unite(0, 1);               // true（併合が起きた）
    uf.unite(1, 3);               // true
    bool same = uf.same(0, 3);    // true
    std::size_t groups = uf.group_count();  // 4
}
```

## 規則

- 名前空間は `jp_union_find`、クラスは `union_find` です。
- 要素は 0 から n - 1 の番号で表します。
- 範囲外の要素（n 以上）を `find`・`unite`・`same` に渡すと、`std::out_of_range` を投げます。
- `unite` は、併合が起きたら `true`、既に同じ群だったら `false` を返します。
- 再帰を使わず、反復で経路圧縮します。要素が多い群でもスタックを使い切りません。
- コピーは既定の動作です。所有権は内部の `std::vector` だけで、生ポインタの `new` / `delete` は使いません。

## 計算量

- `find`・`unite`・`same`: 1 回あたり償却 O(α(n))（α はアッカーマン関数の逆関数）
- `group_count`: O(1)
- 構築: O(n)

## 対象外

- 要素の追加や削除（要素数は構築時に決める）は扱いません。
- 群ごとの要素の一覧や、群の大きさの取得は提供しません。
- 併合の履歴（どの組を併合したか）は記録しません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 要素が 1 つだけ、要素数が 0 の場合の動き
- 併合と同一判定の基本的な動き（同じ群への併合は `false`）
- 全要素を一列に併合したとき、群の数と代表元が正しい
- 10 万要素の連鎖的な併合でも、正しく動く
- 範囲外の要素番号で `std::out_of_range` が投げられる
- ランダムな併合列で、総当たりで作った群と全ての組の同一判定・群の数が一致する

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_union_find.cpp -o test_jp_union_find
./test_jp_union_find
```

## 出典

- Tarjan, R. E. "Efficiency of a Good But Not Linear Set Union Algorithm" (1975)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
