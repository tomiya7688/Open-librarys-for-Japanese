# jp_text_wrap

C++17 で使える、日本語と英数字が混じった文字列の表示幅を求め、指定の表示幅で折り返す位置を計算する小さなヘッダライブラリです。

全角は 2 桁、半角は 1 桁として数えます。折り返しの位置だけを返し、文字列の描画は行いません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-text-wrap の設計書](../../../docs/libraries/jp-text-wrap.md) を正本とします。

## できること

- 1 文字の表示幅: `display_width(char32_t)`
- 文字列の表示幅の合計: `display_width(const std::u32string&)`
- 折り返し位置の一覧: `wrap_positions(const std::u32string&, std::size_t width)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_text_wrap.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_text_wrap.hpp"

#include <cstdio>

int main() {
    namespace jtw = jp_text_wrap;

    // 半角 1・全角 2 で数える
    int a = jtw::display_width(U'A');                 // 1
    int b = jtw::display_width(std::u32string(U"Aあ")); // 3

    // 幅 4 で「あいう」を折り返す（「あい」「う」）
    std::vector<std::size_t> points = jtw::wrap_positions(U"あいう", 4);
    // points == {2}（行の先頭の添字。先頭の 0 は含まない）
}
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Iinclude main.cpp -o app
```

## 規則

- 表示幅は次のとおりです。
  - ASCII（U+0020〜U+007E）と半角カナ（U+FF61〜U+FF9F）は 1。
  - 結合文字（U+0300〜U+036F、濁点・半濁点の結合形 U+3099・U+309A）は 0。
  - 制御文字（U+0000〜U+001F、U+007F）は 0。
  - それ以外（全角・CJK など）は 2。
- `wrap_positions` は、折り返し後の各行の先頭の添字を昇順で返します。先頭の 0 は含みません。空文字列なら空の一覧です。
- 行は、表示幅が `width` を超えないように貪欲に詰めます。
- 幅 0 の文字（結合文字）は直前の文字と同じ行に残し、直前の文字の後ろで分けません。
- 1 文字がその幅より大きい場合（例: 幅 1 に全角 1 文字）は、その文字だけで 1 行にします。無限ループを避けるための規則です。
- 行頭禁止の文字（。、）」』〕］｝〉》】・ー、小書きのかな、！？、全角の閉じ括弧）は、前の行の末尾に残すように扱います。ただし、表示幅の制限を守れる場合に限ります。前の行が 0 文字になる場合は含めません。
- `width` が 0 のときは `std::invalid_argument` を投げます。

## 既知の挙動

- 行頭禁止の文字は全角（幅 2）のため、貪欲な折り返しで前の行に含めると幅を超えます。表示幅の制限を優先するので、その場合は行頭禁止の文字が次の行の先頭に来ることがあります。例: `wrap_positions(U"あい。", 4)` は `{2}`（「。」が行頭になる）。

## 制約

- 文字の表示幅は、上の規則に基づく簡易な判定です。絵文字の幅や、端末ごとの幅の違いは扱いません。
- 文脈（ルビ・約物の連続など）は考慮しません。

## テスト

```bash
cd Cpp/original/jp_text_wrap
cmake -S . -B build -DOLJ_JP_TEXT_WRAP_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_text_wrap.cpp -o jp_text_wrap_test
./jp_text_wrap_test
```
