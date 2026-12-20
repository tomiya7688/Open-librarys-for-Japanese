# jp_manuscript

C++17 で使える、字数から原稿用紙の枚数・行数・最後の 1 枚の字数を求める小さなヘッダライブラリです。

既定は 400 字詰め原稿用紙（1 行 20 字、20 行）です。枚数や行数だけを返し、原稿の描画は行いません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-manuscript の設計書](../../../docs/libraries/jp-manuscript.md) を正本とします。

## できること

- 必要な枚数: `sheets_for(chars, per_sheet = 400)`
- 1 枚の中の行数: `lines_for(chars, per_line = 20)`
- 最後の 1 枚に書いた字数: `remainder_for(chars, per_sheet = 400)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_manuscript.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_manuscript.hpp"

#include <cstdio>

int main() {
    namespace jm = jp_manuscript;

    std::size_t sheets = jm::sheets_for(401);    // 2 枚
    std::size_t last = jm::remainder_for(401);   // 1 字（最後の 1 枚）
    std::size_t lines = jm::lines_for(21);       // 2 行（1 行 20 字の既定）

    // 1 行 10 字として数える場合
    std::size_t lines10 = jm::lines_for(21, 10); // 3 行
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

## 規則

- 枚数（`sheets_for`）は、字数を 1 枚の字数（per_sheet）で割り、端数を切り上げた値です。0 字は 0 枚です。
- 行数（`lines_for`）は、1 枚の中の字数を 1 行の字数（per_line）で割り、端数を切り上げた値です。400 字詰めは 20 字 × 20 行です。
- 残りの字数（`remainder_for`）は、字数を per_sheet で割った余りです。
  - 余りが 0 で字数が 0 より大きい時は per_sheet を返します（ちょうど埋まった）。
  - 字数が 0 の時は 0 を返します。
- 切り上げは整数の計算で行います。浮動小数点は使いません。
- 大きい値でも溢れないように、`(字数 + 字数/枚 - 1)` ではなく、商と余りで判定します。
- per_sheet や per_line が 0 の場合は `std::invalid_argument` を投げます。字数が 0 でも同じです。
- 戻り値はすべて `std::size_t` です。

## 制約

- 字数の数え方（全角・半角・ルビ・約物の扱い）は扱いません。数えた字数を渡してください。
- 原稿用紙の書式（段落の字下げ・縦書きの行配置など）は扱いません。

## テスト

```bash
cd Cpp/original/jp_manuscript
cmake -S . -B build -DOLJ_JP_MANUSCRIPT_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_manuscript.cpp -o jp_manuscript_test
./jp_manuscript_test
```
