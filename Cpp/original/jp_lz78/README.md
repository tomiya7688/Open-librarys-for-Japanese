# jp_lz78

C++17 で使える、LZ78 の辞書符号化と復号の小さなヘッダライブラリです。文字列を「出現済みの語句の辞書番号」と「次の 1 バイト」の組の列に変換し、元へ戻します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-lz78 の設計書](../../../docs/libraries/jp-lz78.md) を正本とします。

## できること

- 文字列を (辞書番号, 文字) の列へ符号化する: `lz78_encode(text)`（日本語の別名は `符号化(text)`）
- (辞書番号, 文字) の列から文字列へ復号する: `lz78_decode(codes)`（日本語の別名は `復号(codes)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_lz78.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_lz78.hpp"

#include <string>
#include <vector>

int main() {
    namespace lz = jp_lz78;

    std::vector<lz::Code> codes = lz::lz78_encode("abababab");  // {(0,'a'), (0,'b'), (1,'b'), (3,'a')}
    std::string text = lz::lz78_decode(codes);                  // "abababa"（末尾の "b" は符号が出ないため含まない）
}
```

## 規則

- 名前空間は `jp_lz78` です。入力は `std::string_view`（バイト列）です。文字単位ではなく、バイト単位で扱います。
- 辞書の番号は 1 から順に振ります。番号 0 は空の語句を表します。
- 符号の型は `jp_lz78::Code`（`std::pair<std::size_t, char>`）です。
- 末尾の語句が辞書にあるだけで、続く文字がない場合は、終端の符号を付けません。そのため、復号結果は元の文字列の接頭辞になります（例: `"aa"` は `{(0,'a')}` になり、復号結果は `"a"`）。
- 空文字列の符号化は空の列を返します。空の列の復号は空文字列を返します。
- 復号で、i 番目（0 から数える）の符号の辞書番号が 0 から i の範囲を超えると、`std::invalid_argument` を投げます。
- 所有権は標準コンテナだけを使い、生ポインタの `new` / `delete` は使いません。

## 計算量

- `lz78_encode`: O(n log n)（辞書に `std::map` を使う）
- `lz78_decode`: 出力の大きさに比例する

## 対象外

- 符号の圧縮（ビット詰めなど）は実装していません。符号は組の列のまま扱います。
- LZ77 や LZW などの他の辞書符号化は実装していません。
- 末尾の語句を失わない符号化（終端の符号の追加）は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 既知の例（`abababab`）の符号と復号結果が仕様どおりである
- 空文字列の符号化と復号が空になる
- 末尾が新しい語句で終わる入力は、往復で完全に一致する
- 末尾の語句が辞書にあるだけの入力は、復号結果が元の接頭辞になる（仕様どおり）
- NUL と 0xFF を含む乱数のバイト列で、復号結果が元の接頭辞になる
- 範囲外の辞書番号で `std::invalid_argument` が投げられる
- 日本語の別名が英語名と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_lz78.cpp -o test_jp_lz78
./test_jp_lz78
```

## 出典

- Ziv, J., & Lempel, A. "Compression of individual sequences via variable-rate coding" (1978)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
