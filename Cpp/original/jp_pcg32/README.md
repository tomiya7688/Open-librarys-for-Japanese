# jp_pcg32

C++17 で使える、PCG-XSH-RR（32 ビット出力）の擬似乱数生成器のヘッダライブラリです。状態は 64 ビットで、同じ seed と stream からは同じ列が出ます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-pcg32 の設計書](../../../docs/libraries/jp-pcg32.md) を正本とします。

## できること

- 生成器を作る: `jp_pcg32::pcg32(seed, stream)`（日本語の別名: `乱数生成(seed, stream)`）
- 32 ビットの乱数を 1 つ取り出す: `next_u32()`（別名: `次の値(gen)`）
- 0 以上 n 未満の一様な値を取り出す: `bounded(n)`（別名: `範囲内の値(gen, n)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_pcg32.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_pcg32.hpp"

#include <cstdint>

int main() {
    jp_pcg32::pcg32 gen(42U, 54U);
    std::uint32_t a = gen.next_u32();   // 32 ビットの乱数
    std::uint32_t b = gen.bounded(6U);  // 0 以上 6 未満の一様な値
    jp_pcg32::pcg32 g2 = jp_pcg32::乱数生成(42U, 54U);
    std::uint32_t c = jp_pcg32::次の値(g2);  // a と同じ値
}
```

## 規則

- `bounded(0)` は `std::invalid_argument` を投げる。
- 同じ seed と stream からは同じ列が出る。
- 異なる stream からは異なる列が出る。
- `bounded` は拒否サンプリングで、剰余による偏りを避ける。
- 状態は 64 ビット。生成器のコピーは状態を複製する。

## テスト

```sh
cmake -S . -B build -DOLJ_JP_PCG32_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

テストは、同じ列になること、異なる列になること、範囲内に収まること、`bounded(0)` の例外、日本語の別名の一致、コピーの複製、`bounded` の粗い一様性を検査します。

参照値は未照合です。論文の既知の初期値の列とは照合していません。

## 出典

- O'Neill（2014）「PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms」の XSH-RR 変換。
- 式は公開された記述から自前で書きました。既存の実装のコードは参照していません。
