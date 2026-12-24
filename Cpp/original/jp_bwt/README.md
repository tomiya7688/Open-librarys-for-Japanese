# jp_bwt

C++17 で使える、Burrows-Wheeler 変換（BWT）と逆変換を行う小さなヘッダライブラリです。文字列を、同じ文字が連続しやすい並びに並べ替えます。圧縮の前処理に使えます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-bwt の設計書](../../../docs/libraries/jp-bwt.md) を正本とします。

## できること

- 文字列を BWT で変換し、変換後の文字列と主インデックスを返す: `bwt_forward(text)`
- 変換後の文字列と主インデックスから、元の文字列に戻す: `bwt_inverse(last, primary)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。区切り記号や辞書は使いません

## 一番簡単な使い方

`include/jp_bwt.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_bwt.hpp"

#include <string>
#include <string_view>

int main() {
    namespace bwt_lib = jp_bwt;

    std::string_view text = "banana";
    bwt_lib::bwt_result forward = bwt_lib::bwt_forward(text);  // last = "nnbaaa", primary = 3
    std::string restored = bwt_lib::bwt_inverse(forward.last, forward.primary);  // "banana"
}
```

## 規則

- 名前空間は `jp_bwt` です。入力は `std::string_view`（UTF-8 のバイト列）です。
- 文字は扱わず、バイト単位で扱います。日本語の 1 文字は 3 バイトとして並びます。
- 区切り記号は付けません。巡回シフトの比較で一意に定めます。同じ巡回シフトが複数あるときは、開始位置の小さい順に並べます（例: `aaaa`）。
- バイトの大小は `unsigned char` の値で比べます。0x00 や 0xFF を含むバイト列も扱えます。
- 空文字列の変換は、`last` が空、`primary` が 0 です。
- `bwt_forward` の結果の `last` は、入力と同じ大きさです。
- `bwt_inverse` で `primary` が範囲外のときは `std::out_of_range` を投げます。空文字列では `primary` は 0 だけが有効です。
- `bwt_inverse` は、`last` が正しい変換結果でなくても例外にはしません。何らかの文字列を返します。
- 所有権は `std::string` と標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量

- `bwt_forward`: O(n log^2 n)（巡回シフトの倍加法と `std::sort`）
- `bwt_inverse`: O(n + 256)（LF 対応をたどる）

## 対象外

- 文字（コードポイント・書記素）単位の変換は行いません。UTF-8 の文字境界は見ません。
- 区切り記号（終端記号）を付ける方式は扱いません。
- 圧縮そのもの（Move-to-Front や Huffman など）は実装していません。
- 大きな入力向けの線形時間の構築（SA-IS など）は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- `banana` の変換結果（`nnbaaa`、主インデックス 3）と、逆変換で元に戻ること
- 空文字列、1 文字、`aaaa` の扱い
- `primary` が範囲外のとき `std::out_of_range` が投げられること
- 日本語と、NUL・0xFF を含むバイト列を、正しく扱うこと
- 小さなランダムな文字列で、素朴な方法（全巡回シフトを並べる）の結果と一致すること
- 長さ 0 から 200 までのランダムな文字列で、変換してから逆変換すると元に戻ること

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_bwt.cpp -o test_jp_bwt
./test_jp_bwt
```

## 出典

- Burrows, M., & Wheeler, D. J. "A block-sorting lossless data compression algorithm" (1994)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
