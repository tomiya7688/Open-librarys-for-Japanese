# jp_interval_tree

C++17 で使える、半開区間 [lo, hi) の集合に対して、点を含む区間と重なる区間を答える静的な区間木のヘッダライブラリです。lo でソートした配列の上に、各部分木の最大 hi を持つ木（augmented な静的 BST）を載せ、枝刈りしながら走査します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-interval-tree の設計書](../../../docs/libraries/jp-interval-tree.md) を正本とします。

## できること

- 区間の列から木を作る: `jp_interval_tree::interval_tree(intervals)`（日本語の別名: `区間木(intervals)`）
- x を含む区間の番号を返す: `query_point(x)`（別名: `点を含む区間(tree, x)`）
- [lo, hi) と重なる区間の番号を返す: `query_overlap(lo, hi)`（別名: `重なる区間(tree, lo, hi)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_interval_tree.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_interval_tree.hpp"

#include <cstddef>
#include <cstdint>
#include <utility>
#include <vector>

int main() {
    namespace it = jp_interval_tree;

    std::vector<std::pair<std::int64_t, std::int64_t>> intervals = {{0, 4}, {2, 6}, {7, 9}};
    it::interval_tree tree(intervals);

    std::vector<std::size_t> a = tree.query_point(3);     // [0, 1]（[0, 4) と [2, 6) が 3 を含む）
    std::vector<std::size_t> b = tree.query_overlap(5, 8); // [1, 2]（[2, 6) と [7, 9) が重なる）
    std::vector<std::size_t> c = it::重なる区間(it::区間木(intervals), 5, 8);  // [1, 2]
}
```

## 規則

- 名前空間は `jp_interval_tree` です。区間は `std::pair<std::int64_t, std::int64_t>` で、first が lo（含む）、second が hi（含まない）です。
- lo < hi の区間だけを受け付けます。違う区間があれば構築時に `std::invalid_argument` を投げます。
- `query_overlap(lo, hi)` は lo < hi でなければ `std::invalid_argument` を投げます。
- 戻り値は元の区間の番号（列の添字、0 始まり）を昇順に並べた列です。該当が無ければ空の列です。
- 端点は含みません。`[1, 3)` は 1 と 2 を含み、3 は含みません。`[0, 2)` と `[2, 4)` は重なりません（端点で接するだけ）。
- 構築後は変更できません（静的な構造）。
- 日本語の別名は、同名の `inline` 関数として提供します。
- 所有権は標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量と記憶量

- 構築: O(n log n)（n は区間の数。lo による並べ替えが支配的）
- 問い合わせ: 枝刈りに基づき、出力の数を含めて対数に近い走査量（最悪の場合は区間の数の線形）
- 追加の記憶量: 区間の数に比例（並べ替えた区間の配列と、部分木の最大 hi の配列）

## 対象外

- 構築後の区間の追加・削除（動的な更新）は対応しません。
- 区間の値は `std::int64_t` の範囲だけを対象にします。
