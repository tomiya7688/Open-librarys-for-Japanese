# jp_fft

C++17 で使える、基数 2 の高速フーリエ変換（Cooley-Tukey 型）のヘッダライブラリです。複素数列の順変換と逆変換を提供します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-fft の設計書](../../../docs/libraries/jp-fft.md) を正本とします。

## できること

- 複素数列の順変換: `fft_transform(input)`（日本語の別名は `高速フーリエ変換(input)`）
- 順変換の逆変換（1/n 正規化）: `fft_inverse(spectrum)`（日本語の別名は `逆高速フーリエ変換(spectrum)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ（`<complex>` を使う）
- 外部依存なし

## 一番簡単な使い方

`include/jp_fft.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_fft.hpp"

#include <vector>

int main() {
    namespace fft = jp_fft;

    std::vector<fft::Complex> signal = {{1, 0}, {0, 0}, {0, 0}, {0, 0}};
    std::vector<fft::Complex> spectrum = fft::fft_transform(signal);  // 全て 1 になる
    std::vector<fft::Complex> back = fft::fft_inverse(spectrum);      // signal に戻る
}
```

## 規則

- 名前空間は `jp_fft` です。複素数は `jp_fft::Complex`（`std::complex<double>`）です。
- 長さは 2 の冪に限ります。長さが 2 の冪でない列（空の列を含む）は `std::invalid_argument` を投げます。
- 順変換は指数の符号が負の定義を使います。`X[m] = sum x[k] exp(-2πi mk/n)` です。
- 逆変換は 1/n の正規化を行います。順変換の結果を渡すと、入力に戻ります（誤差は許容範囲内）。
- 入力は変更しません。結果は新しい `std::vector` で返します。
- 回転因子は段ごとに `std::polar` で直接求め、掛け算の繰り返しによる誤差の蓄積を避けています。
- 実数の列は虚部を 0 にした複素数の列として渡します。

## 計算量

- `fft_transform` / `fft_inverse`: O(n log n)

## 対象外

- 2 の冪でない長さの変換（Bluestein 法など）は実装していません。
- 実数入力専用の高速化（実数 FFT）は実装していません。
- 多次元の変換、窓関数、並列化は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 既知の余弦波 `cos(2π·3k/8)` の周波数成分が、m = 3 と 5 に振幅 4 で現れる
- 単位インパルスの変換が全て 1、定数列の変換が直流成分だけ n になる
- 長さ 1 から 1024 までの 2 の冪の乱数列で、順変換と逆変換の往復が入力に戻る
- パーセバルの等式が成り立つ
- 長さ 0 や 3 などの 2 の冪でない列で `std::invalid_argument` が投げられる
- 日本語の別名が英語名と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_fft.cpp -o test_jp_fft
./test_jp_fft
```

## 出典

- Cooley, J. W., & Tukey, J. W. "An algorithm for the machine calculation of complex Fourier series" (1965)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
