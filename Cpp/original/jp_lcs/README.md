# jp_lcs（C++17）

2 つの UTF-8 文字列の最長共通部分列（LCS）の長さと、その列の 1 つを求めるヘッダのみのライブラリです。比較の単位は UTF-8 のコードポイントです。

## 必要な環境

- C++17 対応のコンパイラ
- CMake 3.16 以上（任意）

## 使い方

`include/jp_lcs.hpp` をインクルードします。ヘッダのみなので、ビルド対象に含めるだけで使えます。

```cpp
#include <cstdio>
#include "jp_lcs.hpp"

int main() {
    // 長さ（コードポイント数）
    std::size_t n = jp_lcs::lcs_length("東京都庁", "京都府庁");  // 3
    // 列（UTF-32）
    std::u32string seq = jp_lcs::lcs("東京都庁", "京都府庁");    // U"京都庁"
    std::printf("%zu\n", n);
}
```

### 公開関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `jp_lcs::lcs_length(a, b)` | `std::size_t` | LCS の長さ |
| `jp_lcs::lcs(a, b)` | `std::u32string` | LCS の 1 つ（コードポイントの列） |

引数は `std::string_view` です。`const char*` や `std::string` をそのまま渡せます。

## 注意点

- 入力は UTF-8 です。不正な UTF-8（途中で終わる列、単独の継続バイト、過長形式、サロゲート、U+10FFFF を超える値）は `std::invalid_argument` を投げます。
- 空の入力は、長さ 0、空の列を返します。
- `lcs_length` は表の 2 行だけを使い、メモリは入力の長さに比例します。
- `lcs` は全表（(n+1)×(m+1) 個の `std::size_t`）を持つため、長い入力ではメモリを多く使います。長さだけで足りる場合は `lcs_length` を使ってください。
- 同じ長さの LCS が複数ある場合、`lcs` は a 側で先頭に近い一致を優先した 1 つを返します（例: `lcs("ab", "ba")` は `U"a"`）。
- 比較はコードポイント単位です。結合文字や濁点の合成は区別しません（「が」と「か」+ 結合濁点は別の文字として扱われます）。
- 文字の正規化（NFC など）は行いません。

## 出典と方針

Wagner と Fischer (1974) の動的計画法の考え方に基づきます。LCS の表の作り方は Hunt と Szymanski の基本の表に従います。既存の実装のコードは読まず、手法の説明から自前で実装しています。

## テストとビルド

```sh
cmake -S . -B build -DOLJ_JP_LCS_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合は次のとおりです。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_lcs.cpp -o test_jp_lcs
./test_jp_lcs
```

テストは既知の例、空入力、不正な UTF-8、総当たりとの比較（決定的な乱数）を検査し、検査件数と失敗件数を表示します。失敗があれば非 0 で終了します。
