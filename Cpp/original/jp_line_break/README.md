# jp_line_break

C++17 で使える、日本語の禁則処理（行頭禁止・行末禁止の文字の扱い）の折り返し判定を行う小さなヘッダライブラリです。

句点や閉じ括弧が行の先頭に来る、開き括弧が行の末尾に残るといった崩れを防ぐために、折り返してよい位置を判定します。判定は文字の表だけで行い、外部依存はありません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-line-break の設計書](../../../docs/libraries/jp-line-break.md) を正本とします。

## できること

- 次の文字の前で折り返してよいか: `can_break_before(char32_t)`
- 直前の文字の後で折り返してよいか: `can_break_after(char32_t)`
- 文字の間で折り返してよいか: `can_break_between(char32_t prev, char32_t next)`
- 文字列の折り返し位置の一覧: `find_break_points(const std::u32string&)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_line_break.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_line_break.hpp"

int main() {
    namespace jl = jp_line_break;

    // 句点の前では折り返さない
    bool a = jl::can_break_before(U'。');      // false
    // 開き鉤括弧の後では折り返さない
    bool b = jl::can_break_after(U'「');       // false
    // 通常の文字の間は折り返してよい
    bool c = jl::can_break_between(U'あ', U'い'); // true

    // 折り返してよい添字の一覧（添字 i は text[i-1] と text[i] の間）
    std::vector<std::size_t> points = jl::find_break_points(U"あ。い");
    // points == {2}
}
```

直接コンパイルする場合:

```bash
c++ -std=c++17 -Iinclude main.cpp -o app
```

## 規則

- 行頭禁止（次の文字の前で折り返さない）: 句点「。」、読点「、」、閉じ括弧（」』）〕］｝〉》】）、中点「・」、長音「ー」、小書きのかな（ぁぃぅぇぉっゃゅょゎ、ァィゥェォッャュョヮ）、感嘆符「！」、疑問符「？」、全角の閉じ括弧類（U+FF09 など）。
- 行末禁止（直前の文字の後で折り返さない）: 開き括弧（「『（〔［｛〈《【）、全角の開き括弧類。
- `can_break_between(prev, next)` は `can_break_after(prev) && can_break_before(next)` です。
- 半角の英数字どうしの間（両方が ASCII の英数字）では折り返しません。
- `find_break_points` は、折り返してよい添字（0 < 添字 < 長さ）を昇順で返します。先頭と末尾は含みません。

```cpp
jl::can_break_between(U'a', U'b');  // false（半角の英数字どうし）
jl::can_break_between(U'あ', U'。'); // false（次が行頭禁止）
jl::can_break_between(U'「', U'あ'); // false（直前が行末禁止）
```

## 関数

| 関数 | 戻り値 | 例外 |
| --- | --- | --- |
| `can_break_before(char32_t next)` | 折り返してよければ `true` | `noexcept` |
| `can_break_after(char32_t prev)` | 折り返してよければ `true` | `noexcept` |
| `can_break_between(char32_t prev, char32_t next)` | 折り返してよければ `true` | `noexcept` |
| `find_break_points(const std::u32string& text)` | `std::vector<std::size_t>`（昇順の添字） | 結果のメモリ確保に失敗すると `std::bad_alloc` |

## 制約

- 禁則の表は基本的な文字だけを扱います。表にない文字は、折り返しを禁止しません。
- 文脈（ルビ・約物の連続など）は考慮しません。

## テスト

```bash
cd Cpp/original/jp_line_break
cmake -S . -B build -DOLJ_JP_LINE_BREAK_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

直接コンパイルする場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_line_break.cpp -o jp_line_break_test
./jp_line_break_test
```
