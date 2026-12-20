# jp_bracket_check

C++17 で使える、日本語の括弧の対応を検査する小さなヘッダライブラリです。

原稿や文章で、括弧の閉じ忘れや対応の誤りを見つけるために使います。文字列を書き換えたり、括弧を補ったりはしません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-bracket-check の設計書](../../../docs/libraries/jp-bracket-check.md) を正本とします。

## できること

- 括弧が正しく対応しているかを調べる: `is_balanced(text)`
- 最初に対応しない括弧の位置（バイト）を調べる: `first_unbalanced_offset(text)`

## 対象の括弧

次の 12 文字（6 組）を対象にします。

| 組 | 開き | 閉じ |
| --- | --- | --- |
| 丸括弧 | （ | ） |
| 鉤括弧 | 「 | 」 |
| 二重鉤括弧 | 『 | 』 |
| 角括弧（全角） | ［ | ］ |
| 亀甲括弧 | 〔 | 〕 |
| 隅付き括弧 | 【 | 】 |

- ASCII の括弧（`(` `)` `[` `]` `{` `}` `<` `>` など）は対象外です。
- 対象の括弧を含まない文字列は正しいと判定します。

## 規則

- 開き括弧は、同じ組の閉じ括弧でだけ閉じます。「」を『』で閉じると不正です。
- 対応する開き括弧のない閉じ括弧は不正です。
- 閉じていない開き括弧は不正です。
- `first_unbalanced_offset` は、最初に問題が見つかった位置を返します。
  - 組が違う閉じ括弧、または対応する開き括弧のない閉じ括弧は、その閉じ括弧の位置を返します。
  - 末尾まで見ても閉じていない開き括弧が残った時は、残ったもののうち最も内側（末尾に近い方）の位置を返します。
  - 問題が無ければ `std::string_view::npos` を返します。
- 位置は UTF-8 のバイト位置で、0 から数えます。全角の括弧や「あ」は 3 バイトです。
- 入力は UTF-8 として 1 文字ずつ読みます。不正な UTF-8 は括弧として扱わず、1 バイトずつ読み飛ばします。範囲外は読みません。
- `is_balanced` は内部でメモリを確保するため `noexcept` を付けていません。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_bracket_check.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_bracket_check.hpp"

#include <cstdio>
#include <string_view>

int main() {
    namespace jb = jp_bracket_check;

    bool ok = jb::is_balanced("（あ）");          // true
    bool ng = jb::is_balanced("（あ");            // false（閉じていない）
    std::size_t pos = jb::first_unbalanced_offset("「あ『"); // 6（最も内側の『）
    std::size_t none = jb::first_unbalanced_offset("あいう"); // std::string_view::npos
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

## 制約

- 文字の種類（全角・半角の違い、約物の扱いなど）は見ません。括弧の対応だけを検査します。
- 括弧を修正する機能はありません。

## テスト

```bash
cd Cpp/original/jp_bracket_check
cmake -S . -B build -DOLJ_JP_BRACKET_CHECK_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_bracket_check.cpp -o jp_bracket_check_test
./jp_bracket_check_test
```
