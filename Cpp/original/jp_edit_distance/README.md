# jp_edit_distance

C++17 で使える、UTF-8 文字列の編集距離（Levenshtein 距離）を求める小さなヘッダライブラリです。

文字の単位は Unicode のコードポイントです。日本語の 1 文字を 1 単位として数えるので、表記ゆれの比較や誤字の検出に使えます。アルゴリズムは Wagner-Fischer の動的計画法（1974）を、自前で実装しています。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-edit-distance の設計書](../../../docs/libraries/jp-edit-distance.md) を正本とします。

## できること

- 2 つの UTF-8 文字列の編集距離を返す: `levenshtein(a, b)`
- 距離が上限以下なら距離を、超えるなら上限 + 1 を返す: `levenshtein_within(a, b, limit)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_edit_distance.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_edit_distance.hpp"

#include <cstddef>

int main() {
    namespace ed = jp_edit_distance;

    std::size_t a = ed::levenshtein("猫", "犬");           // 1
    std::size_t b = ed::levenshtein("東京", "東京都");     // 1（コードポイント単位）
    std::size_t c = ed::levenshtein("ゆうびん", "ゆーびん"); // 1
    std::size_t d = ed::levenshtein_within("東京", "大阪府", 2); // 3（上限 2 を超えたので 2 + 1）
}
```

## 規則

- 名前空間は `jp_edit_distance` です。入力は `std::string_view`（UTF-8）です。
- 距離は挿入・削除・置換の最小回数です。置換は、同じコードポイントなら費用 0 です。
- 正規化（結合文字の合成など）は行いません。「e」＋結合アキュートと「é」は、別の文字列として数えます。
- 不正な UTF-8 は、1 バイトずつ 1 文字として扱います。例外は投げません。
- `levenshtein` は行列を 2 行だけ使い、メモリは入力の長さに比例します。
- `levenshtein_within` は、行の最小値が上限を超えた時点で打ち切ります。
- `levenshtein(a, b)` と `levenshtein(b, a)` は同じ値になります。
- `noexcept` は付けていません。メモリ不足の `std::bad_alloc` は、内部の `vector` の挙動に従います。

## 注意

- 文字の数え方はコードポイント単位です。見た目の文字（書記素クラスタ）単位ではありません。
- 絵文字の合字（ZWJ 列など）は、構成するコードポイントごとに数えます。

## テスト

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストは `tests/test_jp_edit_distance.cpp` にあります。空文字列・日本語の表記ゆれ・対称性・コードポイント単位・不正な UTF-8・上限付きの距離（上限以下・超過・最大値）・長い文字列を検査します。

`OLJ_JP_EDIT_DISTANCE_BUILD_TESTS` を `OFF` にすると、テストをビルドしません。

## ファイル

- `include/jp_edit_distance.hpp`: ヘッダライブラリ本体
- `tests/test_jp_edit_distance.cpp`: テスト
- `examples/main.cpp`: 使用例
- `CMakeLists.txt`: ビルド設定
