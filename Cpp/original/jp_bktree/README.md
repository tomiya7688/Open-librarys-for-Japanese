# jp_bktree

C++17 で使える、BK 木（Burkhard-Keller tree）による近似文字列検索の小さなヘッダライブラリです。レーベンシュタイン距離（編集距離）を距離関数とし、閾値以下の距離にある語を、全件比較より少ない距離計算で探します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-bktree の設計書](../../../docs/libraries/jp-bktree.md) を正本とします。

## できること

- 空の BK 木を作る: `bktree_new()`（日本語の別名は `BK木_作成()`）
- 語を木へ追加する: `bktree_insert(tree, word)`（日本語の別名は `BK木_追加`）。同じ語は追加せず、`false` を返す
- 閾値以下の編集距離にある語を探す: `bktree_search(tree, query, threshold)`（日本語の別名は `BK木_検索`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_bktree.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_bktree.hpp"

#include <string>
#include <vector>

int main() {
    namespace bk = jp_bktree;

    bk::BkTree tree = bk::bktree_new();
    bk::bktree_insert(tree, "東京");
    bk::bktree_insert(tree, "東京都");
    bk::bktree_insert(tree, "京都");

    std::vector<std::string> hits = bk::bktree_search(tree, "東京府", 1);  // {"東京", "東京都"}
}
```

## 規則

- 名前空間は `jp_bktree` です。語は UTF-8 のバイト列（`std::string_view`）として渡します。
- 距離は UTF-8 のコードポイント単位で数えます。例えば「東京」と「東京都」の距離は 1 です。
- 不正な UTF-8 のバイトは、1 バイトずつ別の文字として数えます。異なるバイト列は必ず異なるコードポイント列になるため、距離 0 は同一の語だけを表します。
- 閾値が負の数のときは `std::invalid_argument` を投げます。
- 同一文字列の重複は追加しません（`bktree_insert` は `false` を返す）。
- 検索結果は辞書順に並び、重複しません。
- 空の木に対する検索は空の結果を返します。

## 計算量

- 距離の計算: O(len(a) × len(b))。コードポイントの列を作るためメモリを使う。
- 検索: 木の頂点数に対し、三角不等式による枝刈りで調べる頂点を減らす。最悪の場合は全件を調べる。
- 追加: 木の深さに比例する距離計算を行う。

## 対象外

- 語の削除には対応していません。
- Damerau-Levenshtein（隣接文字の入れ替えを 1 とする距離）には対応していません。距離はレーベンシュタイン距離のみです。
- 大文字・小文字や全角・半角の正規化は行いません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 既知の例で、編集距離が仕様どおりである（日本語、不正バイト、4 バイトの文字を含む）
- 重複は追加されず、追加の結果が `true` / `false` で分かる
- 閾値 0 で完全一致だけを返す
- 空の木の検索が空の結果を返す
- 負の閾値で `std::invalid_argument` が投げられる
- 乱数の語彙で、全件線形探索と結果が一致する
- 日本語の別名が英語名と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_bktree.cpp -o test_jp_bktree
./test_jp_bktree
```

## 出典

- Burkhard, W. A., & Keller, R. M. "Some approaches to best-match file searching" (1973)
- Levenshtein, V. I. (1966)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
