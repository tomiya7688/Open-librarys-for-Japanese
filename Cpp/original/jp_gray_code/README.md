# jp_gray_code

C++17 で使える、二進数とグレイ符号（反射二進符号）を相互に変換する小さなヘッダライブラリです。隣り合う値のビットが 1 つだけ変わる符号を作り、誤りの少ない符号化に使えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-gray-code の設計書](../../../docs/libraries/jp-gray-code.md) を正本とします。

## できること

- 二進数の値をグレイ符号に変換する: `to_gray(n)`（日本語の別名 `グレイ符号化`）
- グレイ符号を二進数の値に戻す: `from_gray(g)`（日本語の別名 `グレイ復号`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_gray_code.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_gray_code.hpp"

#include <cstdint>

int main() {
    namespace gray = jp_gray_code;

    std::uint64_t code = gray::to_gray(5);      // 7（二進数 101 → グレイ符号 111）
    std::uint64_t value = gray::from_gray(code); // 5
    std::uint64_t code_ja = gray::グレイ符号化(5); // 7（to_gray と同じ）
}
```

## 規則

- 入力と戻り値は `std::uint64_t` です。
- 例外は投げません。
- 復号は下位へ向けて XOR を累積する方法で行い、64 ビット全体で往復が一致します。
- 関数はすべて `inline` で、ヘッダだけで使えます。

## テスト

`tests/test_jp_gray_code.cpp` で次を検査します。

- 往復一致（0・1・最大値・固定 seed のランダム値）
- 隣接する 0 から 2^12−1 の値の符号が、1 ビットだけ異なること
- `to_gray(0..7)` が `0, 1, 3, 2, 6, 7, 5, 4` になること
- 日本語の別名が英語名の関数と同じ結果を返すこと

```sh
cmake -S . -B build -DOLJ_JP_GRAY_CODE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```
