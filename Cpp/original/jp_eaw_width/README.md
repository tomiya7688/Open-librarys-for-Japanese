# jp_eaw_width

C++17 で使える、Unicode の East Asian Width（UAX #11）の考え方で文字の表示幅（0・1・2）を判定する小さなヘッダライブラリです。

ターミナルや表で、全角・半角・結合文字の幅を揃えるために使います。全 Unicode の幅表は扱わず、主要なブロックだけを対象とします。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-eaw-width の設計書](../../../docs/libraries/jp-eaw-width.md) を正本とします。

## できること

- 1 つのコードポイントの表示幅を返す: `char_width(cp, ambiguous_wide)`
- UTF-8 文字列の表示幅の合計を返す: `text_width(text, ambiguous_wide)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_eaw_width.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_eaw_width.hpp"

#include <cstddef>

int main() {
    namespace ew = jp_eaw_width;

    std::size_t a = ew::char_width(U'A', false);          // 1
    std::size_t b = ew::char_width(U'あ', false);         // 2
    std::size_t c = ew::text_width("あいうabc", false);   // 2 + 2 + 2 + 1 + 1 + 1 = 9
    std::size_t d = ew::text_width("α", false);           // 1（曖昧幅を半角として数える）
    std::size_t e = ew::text_width("α", true);            // 2（曖昧幅を全角として数える）
}
```

## 表示幅の規則

| 幅 | 対象 |
| --- | --- |
| 0 | 結合文字（U+0300〜U+036F）、ゼロ幅スペース（U+200B）、ZWJ（U+200D） |
| 2 | 漢字（U+4E00〜U+9FFF など）、かな（U+3040〜U+30FF）、全角形（U+FF01〜U+FF60）、ハングル（U+AC00〜U+D7A3）など |
| 1 | 上記以外（ASCII を含む） |

- 曖昧幅（ギリシャ文字 U+0391〜U+03C9）は、`ambiguous_wide` が `true` のときだけ幅 2 になります。
- 0x10FFFF を超える値や、不正な UTF-8 のバイトは幅 1 として数えます。例外は投げません。
- `char_width` は `noexcept` です。

## 注意

- 幅表は主要なブロックだけを自前で書いています。表に無い文字は幅 1 になります。
- 実際の端末の表示幅は、フォントや端末の設定で変わることがあります。

## テスト

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストは `tests/test_jp_eaw_width.cpp` にあります。ASCII・全角・結合文字・曖昧幅の切り替え・文字列の合計・上限超えと不正な UTF-8 を検査します。

`OLJ_JP_EAW_WIDTH_BUILD_TESTS` を `OFF` にすると、テストをビルドしません。

## ファイル

- `include/jp_eaw_width.hpp`: ヘッダライブラリ本体
- `tests/test_jp_eaw_width.cpp`: テスト
- `examples/main.cpp`: 使用例
- `CMakeLists.txt`: ビルド設定
