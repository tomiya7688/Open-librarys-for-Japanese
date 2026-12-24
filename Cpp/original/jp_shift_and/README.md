# jp_shift_and

C++17 で使える、ビット並列の Shift-And 法による部分文字列検索の小さなヘッダライブラリです。UTF-8 の文字列から、パターンの一致する位置をコードポイント単位で求めます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-shift-and の設計書](../../../docs/libraries/jp-shift-and.md) を正本とします。出典は Baeza-Yates と Gonnet（1992）で、式と手順は出典の説明から自前で実装しています。

## できること

- 一致するすべての開始位置を返す: `shift_and::find_all(text, pattern)`
- 最初の一致の開始位置を返す: `shift_and::find_first(text, pattern)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。辞書や形態素解析は使いません

## 一番簡単な使い方

`include/jp_shift_and.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_shift_and.hpp"

#include <cstddef>
#include <optional>
#include <vector>

int main() {
    namespace sa = shift_and;

    std::vector<std::size_t> all = sa::find_all("東京都東京都", "東京"); // {0, 3}
    std::optional<std::size_t> first = sa::find_first("東京都東京都", "東京"); // 0
    std::vector<std::size_t> none = sa::find_all("abc", "d");           // 空
}
```

## 規則

- 名前空間は `shift_and` です。入力は `std::string_view`（UTF-8）です。
- 位置は、バイト数ではなく**コードポイント単位**です。「東京都東京都」で「東京」の 2 番目の位置は 3 です（バイトでは 9）。
- 重なる一致も数えます。`find_all("aaaa", "aa")` は `{0, 1, 2}` です。
- パターンは 1 〜 64 コードポイントです。空、または 64 を超えるパターンは `std::invalid_argument` を投げます。
- 入力は UTF-8 です。不正な UTF-8（不正な先頭バイト・途中で切れた列・過長形式・サロゲート・0x10FFFF を超える値）は、本文でもパターンでも `std::invalid_argument` を投げます。
- 本文が空のときは、一致がないものとして空の列、または `std::nullopt` を返します。
- 所有権は標準コンテナ（`std::vector`、`std::unordered_map`）だけを使い、生ポインタと手動のメモリ管理は使いません。
- 状態は 64 ビットの整数 1 個で持つため、1 文字あたりの更新は定数回の整数演算です。計算量は本文の長さに比例します。

## 注意点

- 検索の前に、本文とパターンを両方とも先頭から検査します。不正な UTF-8 は、一致の有無にかかわらず例外になります。
- 結合文字や異体字の区別はしません。見た目の文字の単位で探すには、書記素の単位を扱う別のライブラリ（例: `jp_grapheme_count`）と組み合わせてください。
- 文字列の正規化（合成済みの「é」と「e」+ 結合アクセントの同一視など）は行いません。
- 大量の文字列を探す用途には、本文を 1 回ずつ走査するので、パターンごとに本文を走査する形になります。

## テスト

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストは `tests/test_jp_shift_and.cpp` にあります。ASCII・日本語・4 バイト文字の位置、先頭・末尾・重なる一致、パターン長の境界（1・64・65・0）、不正な UTF-8、直接探索との乱数比較を検査します。検査件数と失敗件数を表示し、失敗があれば非 0 で終了します。

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_shift_and.cpp -o test_jp_shift_and
./test_jp_shift_and
```

`OLJ_JP_SHIFT_AND_BUILD_TESTS` を `OFF` にすると、テストをビルドしません。

## ファイル

- `include/jp_shift_and.hpp`: ヘッダライブラリ本体
- `tests/test_jp_shift_and.cpp`: テスト
- `examples/main.cpp`: 使用例
- `CMakeLists.txt`: ビルド設定
