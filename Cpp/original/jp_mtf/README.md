# jp_mtf

C++17 で使える、move-to-front（MTF）符号化と復号の小さなヘッダライブラリです。各バイトを、リスト内の位置の符号に置き換えます。BWT の後段に置くと、同じ文字が続く列を小さい数値の連続にできます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-mtf の設計書](../../../docs/libraries/jp-mtf.md) を正本とします。

## できること

- バイト列を move-to-front 符号化する: `mtf_encode(text)`（日本語の別名 `前向き符号化`）
- 符号の列から元のバイト列を復元する: `mtf_decode(codes)`（日本語の別名 `復号`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_mtf.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_mtf.hpp"

#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

int main() {
    namespace mtf = jp_mtf;

    std::string_view text = "banana";
    std::vector<std::uint8_t> codes = mtf::mtf_encode(text);  // {98, 98, 110, 1, 1, 1}
    std::string back = mtf::mtf_decode(codes);                // "banana"
}
```

## 規則

- 名前空間は `jp_mtf` です。入力は `std::string_view`（バイト列）、符号は `std::vector<std::uint8_t>` です。
- 先頭のリストは 0〜255 の昇順です。どの符号化・復号も、この初期状態から始まります。
- 符号化の結果は、入力と同じ大きさです。各符号は 0〜255 の範囲に収まります。
- 同じバイトが続くと、2 回目以降の符号は 0 になります。
- 復号は符号の範囲を検査しません。符号は `uint8_t` なので、範囲外の値は作れません。例外は投げません。
- 空の入力を符号化すると空になり、空の符号を復号すると空の文字列になります。
- 入力と出力は値として扱い、生ポインタの `new` / `delete` は使いません。

## 計算量

- `mtf_encode` / `mtf_decode`: O(256 n)（n は入力の大きさ。リストの探索と先頭への移動に 256 要素の配列を使う）

## 対象外

- BWT（Burrows-Wheeler 変換）は含みません。
- 符号の後段の符号化（ハフマン符号や算術符号など）は実装していません。
- 文字（コードポイント・書記素）単位の符号化は行いません。バイト単位で扱います。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 「banana」などの既知の例が、手で求めた符号と一致する
- 空の入力と 1 バイトの入力が正しく扱われる
- 日本語（UTF-8）の入力が、参照実装と一致し、往復で元に戻る
- 0〜255 の全バイト値を含む列が往復で元に戻る
- 固定の乱数種で作った列が、参照実装と一致し、往復で元に戻る

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_mtf.cpp -o test_jp_mtf
./test_jp_mtf
```

## 出典

- Bentley, J. L., Sleator, D. D., Tarjan, R. E., & Wei, V. K. "A locally adaptive data compression scheme" (1986)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
