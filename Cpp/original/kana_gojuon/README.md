# kana_gojuon

C++17 で使える、ひらがな・カタカナの五十音の「行」と「段」を判定する小さなヘッダライブラリです。

ある文字が五十音のどの行・どの段かを返します。五十音以外の文字は「行なし」と判定します。描画や読みの変換は行いません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [kana-gojuon の設計書](../../../docs/libraries/kana-gojuon.md) を正本とします。

## 要約

- 行を返す: `kana_gojuon::row_of(c)`（`Row`）
- 段を返す: `kana_gojuon::dan_of(c)`（`Dan`）
- 五十音かを判定: `kana_gojuon::is_gojuon(c)`（`bool`）

## できること

- ひらがな（U+3041〜U+3096）とカタカナ（U+30A1〜U+30F6）を判定します。
- カタカナはひらがなと同じ行・段に写します。
- 小書きの仮名・濁音・半濁音も、基になる仮名の行と段に写します。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/kana_gojuon.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "kana_gojuon.hpp"

int main() {
    namespace kg = kana_gojuon;

    kg::Row r1 = kg::row_of(U'か');   // Row::Ka
    kg::Dan d1 = kg::dan_of(U'か');   // Dan::A
    kg::Row r2 = kg::row_of(U'ガ');   // Row::Ka（カタカナも同じ）
    kg::Row r3 = kg::row_of(U'ぱ');   // Row::Ha（半濁音は Ha 行 A 段）
    bool g1 = kg::is_gojuon(U'ゃ');   // true（小書きの や行）
    bool g2 = kg::is_gojuon(U'ん');   // false（行なし）
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

すべての関数は `noexcept` で、例外を投げません。

## 規則

### 対象範囲

- 対象は、ひらがな（U+3041〜U+3096）とカタカナ（U+30A1〜U+30F6）です。
- 対象外の文字（漢字・英数字・記号など）は `Row::None` と `Dan::None` を返します。

### 基本の 46 字

- あ〜ん の 46 字を、行と段に写します。
- `ん` は行なし（`Row::None`）です。

### 小書きの仮名

- `ぁぃぅぇぉ` は あ行（段はそれぞれ あ・い・う・え・お）です。
- `ゃゅょ` は や行（段は あ・う・お）です。
- `ゎ` は わ行 あ段です。
- カタカナの小書き（`ァィゥェォ`・`ャュョ`・`ヮ`）も同じ行・段になります。

### 行なしになる文字

- `っ`（小書きのつ）と `ゕ`・`ゖ`（カタカナ `ヵ`・`ヶ`）は、五十音に含めず `Row::None` と `Dan::None` にします。
- `ゔ`（カタカナ `ヴ`）、`ゝ`・`ゞ`・`ヽ`・`ヾ`（くり返し記号）、`ー`（長音符）、濁点・半濁点は `Row::None` です。

### ゐ・ゑ

- `ゐ` は わ行の い段、`ゑ` は わ行の え段として扱います。
- カタカナの `ヰ`・`ヱ` も同じです。

### 濁音・半濁音

- 濁音・半濁音は清音と同じ行・段に写します。
- 例: `が` は Ka 行 A 段（`ガ` も同じ）、`ぱ` は Ha 行 A 段です。

## 制約

- 文字の読み（ひらがなとカタカナの相互変換、読みの判定）は扱いません。
- 「行」「段」の判定だけを行い、五十音順の並べ替えは扱いません。

## テスト

```bash
cd Cpp/original/kana_gojuon
cmake -S . -B build -DOLJ_KANA_GOJUON_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_kana_gojuon.cpp -o kana_gojuon_test
./kana_gojuon_test
```

テストでは、基本 46 字（ひらがな・カタカナ）、行なしの文字、小書き、ゐ・ゑ、濁音・半濁音、ひらがなの全範囲とカタカナの一致を確かめます。
