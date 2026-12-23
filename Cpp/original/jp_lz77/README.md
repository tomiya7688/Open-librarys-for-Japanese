# jp_lz77（C++17）

LZ77 の辞書式符号化で、バイト列を圧縮し、元に戻すヘッダのみのライブラリです。外部の辞書や形態素解析は使いません。

## 要約

- 入力のバイト列を「（距離, 長さ, 次の文字）」の列に変換する `lz77::compress` と、その列から元のバイト列に戻す `lz77::decompress` を提供します。
- 出典は Ziv & Lempel, "A Universal Algorithm for Sequential Data Compression" (1977) です。手法の説明から自前で実装しています。
- 設計の正本は [docs/libraries/jp-lz77.md](../../../docs/libraries/jp-lz77.md) です。

## 使い方

```cpp
#include "jp_lz77.hpp"

#include <string>
#include <vector>

int main() {
    const std::string input = "吾輩は猫である。吾輩は猫である。";

    // 窓の大きさを省略すると 4096 になる
    const std::vector<lz77::token> tokens = lz77::compress(input);

    // 符号語から元のバイト列に戻す
    const std::string restored = lz77::decompress(tokens);
    return restored == input ? 0 : 1;
}
```

- `lz77::token` は `distance`（距離）、`length`（長さ）、`next`（次の文字、1バイト）のフィールドを持つ構造体です。
- `compress(bytes, window)` は `std::string_view` を受け取ります。`window` の既定値は 4096 です。
- `decompress(tokens)` は `std::string` を返します。

## 注意点

- `window` は 1 以上にしてください。0 を渡すと `std::invalid_argument` が投げられます。
- 不正な符号語（現在の位置より前を指さない距離、長さ 0 なのに距離が 0 以外のもの）を `decompress` に渡すと `std::invalid_argument` が投げられます。
- 入力はバイト単位で扱います。符号語の区切りは UTF-8 の文字境界とは一致しません。
- 一致の探索は総当たりです。計算量は概ね「入力長 × window × 一致長」です。大きな入力では時間がかかります。
- 空の入力は空の符号語の列になります。また、一致は最後の1バイトを残して求めるため、符号語の列の最後の要素は必ず「次の文字」を持ちます。
- `decompress` は窓の大きさを受け取らないため、窓の上限は検査しません。現在の位置より前であることだけを検査します。

## ビルドとテスト

```sh
cmake -S . -B build -DOLJ_JP_LZ77_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

- `OLJ_JP_LZ77_BUILD_TESTS` の既定値は ON です。OFF にするとテストをビルドしません。
- 検査は `tests/test_jp_lz77.cpp` で行います。検査件数と失敗件数を表示し、失敗があれば非 0 で終了します。
- 例は `examples/main.cpp` にあります。
