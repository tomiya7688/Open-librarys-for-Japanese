# jp_hyperloglog

C++17 で使える、文字列の異なり数（種類の数）を少ないメモリで近似して数える小さなヘッダライブラリです。HyperLogLog の手法を使います。

大量の日本語の文章から、異なり語や異なり文字列の数を、全部を保持せずに求めたいときに使います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-hyperloglog の設計書](../../../docs/libraries/jp-hyperloglog.md) を正本とします。

## できること

- 文字列（UTF-8 のバイト列）を追加する: `add(bytes)`
- 異なり数の推定値を返す: `estimate()`
- 同じ精度の別のカウンタを合併する: `merge(other)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。ハッシュは FNV-1a の 64 ビット版を使い、攪拌してから使います

## 一番簡単な使い方

`include/jp_hyperloglog.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_hyperloglog.hpp"

#include <cstdio>
#include <string>

int main() {
    // 精度 12（レジスタ数 4096）のカウンタ
    jp_hyperloglog::hyperloglog counter(12);

    for (int i = 0; i < 1000; ++i) {
        counter.add("語-" + std::to_string(i));
    }

    std::printf("%.1f\n", counter.estimate());  // おおよそ 1000
}
```

## 精度について

- `precision` は 4 以上 16 以下で指定します。レジスタ数は 2 の `precision` 乗です。
- 範囲外の値は `std::invalid_argument` を投げます。
- 精度が大きいほど誤差は小さくなりますが、メモリは増えます。標準誤差はおおよそ `1.04 / sqrt(レジスタ数)` です。精度 12 では約 1.6 %、精度 14 では約 0.8 % です。

## 合併（merge）

同じ精度のカウンタを `merge` すると、両方に入った要素を合わせた結果になります。全部を 1 つのカウンタに入れた結果と一致します。精度が違うカウンタを渡すと `std::invalid_argument` を投げます。

## 注意

- 同じ文字列を何度 `add` しても、推定値は変わりません。
- 推定値は近似です。少ない件数では線形計数で補正し、空のカウンタは 0 を返します。
- 大きい範囲の補正は入れていません。ハッシュは 64 ビットを使います。

## テスト

```sh
cmake -S . -B build -DOLJ_JP_HYPERLOGLOG_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

テストは、空のカウンタ、既知の件数の誤差、重複の扱い、merge の一致、精度の範囲、精度の違う merge を確かめます。
