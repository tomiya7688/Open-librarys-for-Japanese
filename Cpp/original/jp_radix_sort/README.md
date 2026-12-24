# jp_radix_sort

C++17 で使える、非負の整数（`std::uint32_t`）の列を LSD 基数ソートで昇順に並べる小さなヘッダライブラリです。8 ビットずつ 4 回の安定な計数ソートを行います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-radix-sort の設計書](../../../docs/libraries/jp-radix-sort.md) を正本とします。

## できること

- 値の列を昇順に並べた新しい `std::vector<std::uint32_t>` を返す: `jp_radix_sort::radix_sort(values)`（日本語の別名: `基数ソート(values)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_radix_sort.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_radix_sort.hpp"

#include <cstdint>
#include <vector>

int main() {
    std::vector<std::uint32_t> values = {170U, 45U, 75U, 90U, 802U};
    std::vector<std::uint32_t> sorted = jp_radix_sort::radix_sort(values);  // 45, 75, 90, 170, 802
    auto same = jp_radix_sort::基数ソート(values);                          // radix_sort と同じ結果
}
```

入力の `values` は変更されません。戻り値は新しい列です。

## 規則

- 入力と戻り値は `std::vector<std::uint32_t>`。大きさは同じです。
- 例外は投げません（メモリ不足を除く）。
- 計算量は要素数を n として O(n) です（桁数 4、区画数 256 は定数）。
- 作業用に、入力と同じ大きさの列を 1 つ使います。

## テスト

CMake でビルドできます（既定でテストを作る）。

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストは固定の seed の乱数の列と、空・1 要素・全部同じ・逆順・最大値 0xFFFFFFFF を含む入力を `std::sort` の結果と照合します。失敗があれば非 0 で終了します。

## ファイル

- `include/jp_radix_sort.hpp`: ライブラリ本体
- `tests/test_jp_radix_sort.cpp`: 検査
- `examples/main.cpp`: 使い方の例
- `CMakeLists.txt`: ビルド設定（`OLJ_JP_RADIX_SORT_BUILD_TESTS` で検査のビルドを切り替える、既定は ON）
