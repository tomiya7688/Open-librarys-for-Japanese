# jp_suffix_array

C++17 で使える、UTF-8 文字列（バイト列）の接尾辞配列を作る小さなヘッダライブラリです。倍加法（prefix doubling）で接尾辞配列を作り、Kasai 法で最長共通接頭辞（LCP）の配列を作ります。接尾辞配列を使った部分文字列の検索もできます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-suffix-array の設計書](../../../docs/libraries/jp-suffix-array.md) を正本とします。

## できること

- 接尾辞の開始位置を辞書順に並べた配列を返す: `build_suffix_array(bytes)`
- 隣り合う接尾辞の最長共通接頭辞の長さを返す: `build_lcp(bytes, sa)`
- 二分探索で部分文字列の有無を判定する: `contains(bytes, sa, pattern)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。辞書や形態素解析は使いません

## 一番簡単な使い方

`include/jp_suffix_array.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_suffix_array.hpp"

#include <cstddef>
#include <string_view>
#include <vector>

int main() {
    namespace sa_lib = jp_suffix_array;

    std::string_view text = "banana";
    std::vector<std::size_t> sa = sa_lib::build_suffix_array(text);  // {5, 3, 1, 0, 4, 2}
    std::vector<std::size_t> lcp = sa_lib::build_lcp(text, sa);      // {0, 1, 3, 0, 0, 2}
    bool found = sa_lib::contains(text, sa, "nan");                  // true
}
```

## 規則

- 名前空間は `jp_suffix_array` です。入力は `std::string_view`（UTF-8 のバイト列）です。
- 文字は扱わず、バイト単位で扱います。日本語の 1 文字は 3 バイトとして並びます。
- バイトの大小は `unsigned char` の値で比べます。0x00 や 0xFF を含むバイト列も扱えます。
- 空文字列の接尾辞配列と LCP は空です。空のパターンは、常に含まれると判定します。
- `build_lcp` の結果は、大きさが文字列と同じです。`lcp[r]` は `sa[r - 1]` と `sa[r]` の最長共通接頭辞の長さで、`lcp[0]` は 0 です。
- `sa` の大きさが文字列と違う場合は、`std::invalid_argument` を投げます（`build_lcp` と `contains` の両方）。
- `build_lcp` は、`sa` が 0 から n - 1 の順列でない場合（範囲外の値・重複）も `std::invalid_argument` を投げます。範囲外の読み取りを起こさないためです。
- 所有権は標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量

- `build_suffix_array`: O(n log^2 n)（並べ替えに `std::sort` を使う倍加法）
- `build_lcp`: O(n)（Kasai 法）
- `contains`: O(m log n)（m はパターンの大きさ）

## 対象外

- 文字（コードポイント・書記素）単位の接尾辞配列は作りません。UTF-8 の文字境界は見ません。
- 接尾辞配列の圧縮（wavelet tree や FM-index など）は実装していません。
- 大きな入力向けの線形時間の構築（SA-IS など）は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 小さな文字列の接尾辞配列が、全部の接尾辞を並べ替えた正解と一致する
- LCP が、隣り合う接尾辞を直接比べた結果と一致する
- `contains` が、部分文字列の有無を `std::string::find` の結果と一致させる
- `sa` の大きさや値が規則に反するとき、`std::invalid_argument` が投げられる
- NUL と 0xFF を含むバイト列を、正しく扱う

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_suffix_array.cpp -o test_jp_suffix_array
./test_jp_suffix_array
```

## 出典

- Manber, U., & Myers, G. "Suffix arrays: a new method for on-line string searches" (1993)
- Kasai, T., et al. "Linear-time longest-common-prefix computation in suffix arrays and its applications" (2001)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
