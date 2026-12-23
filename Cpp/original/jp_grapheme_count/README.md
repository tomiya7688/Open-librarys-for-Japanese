# jp_grapheme_count

C++17 で使える、UTF-8 文字列の書記素クラスタ（拡張書記素クラスタ、UAX #29 の一部）を数える小さなヘッダライブラリです。

結合文字・ZWJ 絵文字・異体字セレクタを含む文字列で、人が見る「1 文字」の数を求められます。文字列の長さを `std::string_view::size()`（バイト数）や、コードポイント数で数えると合わない場合に使います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-grapheme-count の設計書](../../../docs/libraries/jp-grapheme-count.md) を正本とします。

## できること

- UTF-8 文字列の書記素クラスタ数を返す: `grapheme_count(text)`
- 各クラスタの開始バイト位置を、先頭から順に返す: `grapheme_boundaries(text)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。Unicode のデータファイルは使わず、範囲の表を自前で持ちます

## 一番簡単な使い方

`include/jp_grapheme_count.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_grapheme_count.hpp"

#include <cstddef>

int main() {
    namespace gc = jp_grapheme_count;

    std::size_t a = gc::grapheme_count("か\u3099");                          // 1（か + 結合点）
    std::size_t b = gc::grapheme_count("e\u0301");                           // 1（e + 結合アクセント）
    std::size_t c = gc::grapheme_count("\U0001F468\u200D\U0001F469\u200D\U0001F467"); // 1（ZWJ 家族）
    std::size_t d = gc::grapheme_count("東京都");                            // 3
    auto starts = gc::grapheme_boundaries("東京都");                         // {0, 3, 6}
}
```

## 規則

- 名前空間は `jp_grapheme_count` です。入力は `std::string_view`（UTF-8）です。
- 結合文字（U+0300〜U+036F）と異体字セレクタ（U+FE00〜U+FE0F）は、直前のクラスタに含めます。仮名の結合点（U+3099〜U+309A）も同じ扱いです。
- ZWJ（U+200D）は、直前と直後を 1 クラスタにします。
- 制御文字（改行など）は、単独のクラスタにします。CR と LF の連結は行わず、2 クラスタになります。
- 不正な UTF-8 は、1 バイトずつ 1 クラスタとして扱います。例外は投げません。不正な 1 バイトの後ろの結合文字は、その 1 バイトには含めず、別のクラスタになります。
- 空文字列は 0 クラスタ、開始位置の列は空です。
- `noexcept` は付けていません。メモリ不足の `std::bad_alloc` は、`grapheme_boundaries` の `vector` の確保で起こりえます（`grapheme_count` は `vector` を使いません）。

## 対象外

次の規則は実装していません。対応していない文字は、区切りの規則に従って数えます。

- Hangul の結合（ハングルの字母の結合）
- 結合文字の一般的な範囲のうち、U+0300〜U+036F・U+3099〜U+309A・U+FE00〜U+FE0F 以外
- 地域指示子（国旗の 2 文字の組）
- 絵文字の修飾子（肌色など）、Prepend、SpacingMark などの UAX #29 の残りの規則
- 正規化（結合文字の合成など）は行いません。合成済みの「é」と「e」+ 結合アクセントは、どちらも 1 クラスタとして数えます。

UAX #29 の全規則を求める場合は、Unicode のデータを使うライブラリを使ってください。

## テスト

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストは `tests/test_jp_grapheme_count.cpp` にあります。ASCII・「か」+ 結合点・「e」+ 結合アクセント・ZWJ 絵文字・異体字セレクタ・不正な UTF-8・制御文字・漢字・空文字列を検査します。

`OLJ_JP_GRAPHEME_COUNT_BUILD_TESTS` を `OFF` にすると、テストをビルドしません。

## ファイル

- `include/jp_grapheme_count.hpp`: ヘッダライブラリ本体
- `tests/test_jp_grapheme_count.cpp`: テスト
- `examples/main.cpp`: 使用例
- `CMakeLists.txt`: ビルド設定
