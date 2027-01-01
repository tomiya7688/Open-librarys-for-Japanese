# jp_xorshift64

C++17 で使える、Marsaglia の xorshift64 による 64 ビットの擬似乱数生成器のヘッダライブラリです。seed から再現可能な系列を作り、`next_u64()` で次の値を返します。

**注意: これは暗号学的な乱数ではありません。** 鍵、トークン、パスワードなど、推測されてはならない値には使わないでください。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-xorshift64 の設計書](../../../docs/libraries/jp-xorshift64.md) を正本とします。

## できること

- seed から生成器を作る: `jp_xorshift64::xorshift64(seed)`（日本語の別名: `シフトXOR乱数64(seed)`）
- 次の 64 ビットの値を得る: `next_u64()`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_xorshift64.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_xorshift64.hpp"

#include <cstdint>

int main() {
    jp_xorshift64::xorshift64 gen(42);
    std::uint64_t a = gen.next_u64();  // 同じ seed なら毎回同じ系列
    std::uint64_t b = gen.next_u64();
    (void)a;
    (void)b;
}
```

## 規則

- 名前空間は `jp_xorshift64` です。クラス `xorshift64` と、同じ型を指す日本語の別名 `シフトXOR乱数64` を提供します。
- 更新式は `x ^= x << 13; x ^= x >> 7; x ^= x << 17;` です（シフト量 13・7・17）。
- seed が 0 のときは、状態 0 のままだと系列が 0 で止まるため、既定の非零値 `0x9E3779B97F4A7C15` に補正します。
- 返す値は 0 になりません（非零の状態から非零の状態へだけ進むため）。
- 例外は投げません。
- 同じ seed からは同じ系列が得られます。系列はコンパイラや環境によらず、この式で決まります。
- 1 つの生成器を複数のスレッドから同時に使うことは想定していません。スレッドごとに別の生成器を作ってください。

## 検証の状態

- 同じ seed の系列が一致すること、seed 0 の補正、系列が 0 にならないこと、日本語の別名の一致をテストで確かめています。
- seed 1 の先頭の値は、式を手で計算した結果（`0x40822041`）と照合しています。
- **未照合**: Marsaglia の論文に載る既知の出力値との照合は行っていません。論文の値を確かめられていないため、この実装が論文の系列と一致するかは確認していません。

## テスト

```sh
g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all -Iinclude tests/test_jp_xorshift64.cpp -o test_jp_xorshift64 && ./test_jp_xorshift64
```

CMake では `OLJ_JP_XORSHIFT64_BUILD_TESTS`（既定 ON）でテストを切り替えます。

## 対象外

- 暗号学的に安全な乱数（CSPRNG）
- 分布の変換（一様な整数の範囲指定、浮動小数点への変換など）
- スレッド間で共有する生成器
