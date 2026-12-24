# jp_huffman

C++17 で使える、UTF-8 文字列の Huffman 符号化・復号を行う小さなヘッダライブラリです。文字の出現頻度から符号表を作り、頻度の高い文字ほど短い bit 列にします。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-huffman の設計書](../../../docs/libraries/jp-huffman.md) を正本とします。出典は Huffman (1952) で、優先度付きキューによる木の構築の手法だけを参考にしています。

## できること

- 文字列の出現頻度から符号表を作る: `huffman_code::build(text)`
- 文字列を bit 列に符号化する: `code.encode(text)`
- bit 列を元の UTF-8 文字列に戻す: `code.decode(bits)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。辞書や形態素解析は使いません

## 一番簡単な使い方

`include/jp_huffman.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_huffman.hpp"

#include <iostream>
#include <string>

int main() {
    const std::string text = "こんにちは、世界";

    // 文章から符号表を作る
    const jp_huffman::huffman_code code = jp_huffman::huffman_code::build(text);

    // 符号化して bit 列にする
    const std::vector<bool> bits = code.encode(text);

    // 復号すると元の文章に戻る
    std::cout << code.decode(bits) << "\n";
}
```

## 注意点

- 符号表は `build` に渡した文字列から作ります。符号化と復号には、同じ符号表（同じ `huffman_code` オブジェクト）を使ってください。別の文字列から作った符号表では、正しく復号できません。
- 文字の単位は UTF-8 のコードポイントです。`size()` はバイト数なので、符号化後の長さはバイト数とは関係ありません。
- 不正な UTF-8 は `std::invalid_argument` を投げます。`build` と `encode` の両方で検査します。
- 符号表にない文字を `encode` すると `std::invalid_argument` を投げます。
- 符号に対応しない bit 列や、途中で終わった bit 列を `decode` すると `std::invalid_argument` を投げます。
- 1 種類の文字だけの入力では、その文字に 1 ビットの符号（0）を割り当てます。
- 空文字から作った符号表は空です。空の bit 列は空文字に復号され、空でない bit 列はエラーになります。
- 出現頻度が同じ文字は、コードポイントの小さい順に並べて符号を決めます。同じ入力からは、いつも同じ符号表ができます。
- 符号表（符号の一覧）そのものは公開していません。符号の長さを知りたい場合は `code.encode("文字")` の結果の大きさを使ってください。

## テスト

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_huffman.cpp -o /tmp/jp_huffman_test
/tmp/jp_huffman_test
```

CMake を使う場合は、`OLJ_JP_HUFFMAN_BUILD_TESTS`（既定は ON）でテストのビルドを切り替えます。
