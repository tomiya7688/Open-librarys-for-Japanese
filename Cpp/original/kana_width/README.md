# kana_width

C++17 で使える、半角カタカナと全角カタカナを相互に変換する小さなヘッダライブラリです。

古い基幹システムや CSV では、カタカナが半角で入っていることがよくあります。全角へ揃える処理を、外部依存なしで行えます。濁点・半濁点（ﾞ ﾟ）は 1 文字に結合し、ヴ・ヷなどの拡張も扱います。変換は表だけで行います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [kana-width の設計書](../../../docs/libraries/kana-width.md) を正本とします。

## できること

- 半角→全角: `to_fullwidth_kana(std::u32string)`
- 全角→半角: `to_halfwidth_kana(std::u32string)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/kana_width.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "kana_width.hpp"

int main() {
    namespace kw = kana_width;

    std::u32string a = kw::to_fullwidth_kana(U"ｶﾞｯｺｰ");   // U"ガッコー"
    std::u32string b = kw::to_halfwidth_kana(U"パーティー"); // U"ﾊﾟｰﾃｨｰ"
}
```

直接コンパイルする場合:

```bash
c++ -std=c++17 -Iinclude main.cpp -o app
```

## 変換の規則

- 半角の清音は 1 対 1 で全角にします（例: ｱ → ア）。
- 半角の後ろに続く濁点 `ﾞ`（U+FF9E）・半濁点 `ﾟ`（U+FF9F）は、基本の字と結合して 1 文字にします（例: ｶﾞ → ガ、ｳﾞ → ヴ、ﾊﾟ → パ）。
- 結合できない濁点・半濁点は、そのまま残します（例: 単独の `ﾞ`、`ｱﾞ` の `ﾞ`）。
- 全角→半角では、濁音・半濁音を基本の字と濁点・半濁点の 2 文字に分けます（例: ガ → ｶﾞ、パ → ﾊﾟ）。
- 長音「ー」（U+30FC）と中点「・」（U+30FB）は変換せず残します。
- 半角の長音 `ｰ`（U+FF70）と半角の中点 `･`（U+FF65）は、全角の「ー」「・」へ変換します。
- ひらがな・漢字・英数字など、対応のない文字はそのまま残します。
- 例外は投げません。ただし、結果の文字列のメモリ確保に失敗すると `std::bad_alloc` を投げることがあります。

```cpp
kw::to_fullwidth_kana(U"ｳﾞ");   // U"ヴ"
kw::to_fullwidth_kana(U"ﾞ");    // U"\uFF9E"（結合できないので残る）
kw::to_halfwidth_kana(U"ヷ");   // U"ﾜﾞ"
kw::to_halfwidth_kana(U"ー・"); // U"ー・"（変換せず残る）
```

## 関数

```cpp
std::u32string to_fullwidth_kana(const std::u32string& s);
std::u32string to_halfwidth_kana(const std::u32string& s);
```

- 入力は変更しません。入力と違う長さの新しい文字列を返します（濁音・半濁音は 2 文字に増えることがあります）。

## サンプル

`examples/main.cpp` に使用例があります。ビルドして実行します。

```bash
cmake -S . -B build -DOLJ_KANA_WIDTH_BUILD_TESTS=ON
cmake --build build
./build/kana_width_example
```

## CMake でビルドする

このディレクトリ自体をビルドする場合:

```bash
cmake -S . -B build -DOLJ_KANA_WIDTH_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

サンプル実行ファイルは `kana_width_example`、テストは `kana_width_test` です。テストを作らない場合は `-DOLJ_KANA_WIDTH_BUILD_TESTS=OFF` を指定します。

## 日本語の別名について

C++ では日本語の識別子を使いません（C++ の識別子は ASCII に限るため）。C++ のコードでは、必ず ASCII の名前 `to_fullwidth_kana`・`to_halfwidth_kana` を使ってください。

## ファイル構成

```text
kana_width/
├── CMakeLists.txt
├── README.md
├── include/
│   └── kana_width.hpp
├── examples/
│   └── main.cpp
└── tests/
    └── test_kana_width.cpp
```
