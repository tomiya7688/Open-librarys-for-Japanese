# jp_aho_corasick

C++17 で使える、複数のパターンを一度に探す Aho-Corasick 法のヘッダライブラリです。本文を 1 回走査するだけで、辞書語の全候補の一致（開始位置とパターン番号）を求められます。UTF-8 のコードポイント単位で扱います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-aho-corasick の設計書](../../../docs/libraries/jp-aho-corasick.md) を正本とします。

## できること

- パターン集合からオートマトンを作る: `jp_aho_corasick::automaton(patterns)`
- 本文の全一致を求める: `automaton::find_all(text)`。結果は `match { start, pattern }` の列です

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。ヘッダ `include/jp_aho_corasick.hpp` を置いて include します

## 一番簡単な使い方

```cpp
#include "jp_aho_corasick.hpp"

#include <cstdio>
#include <string>
#include <vector>

int main() {
    namespace aho = jp_aho_corasick;

    const std::vector<std::string> words = {"東京", "京都", "東京都"};
    aho::automaton ac(words);

    // 結果は開始位置の昇順、同じ開始位置ではパターン番号の昇順
    for (const aho::match &m : ac.find_all("東京都と京都")) {
        std::printf("開始位置 %zu: %s\n", m.start, words[m.pattern].c_str());
    }
}
```

実行例の出力は次のとおりです。

```text
開始位置 0: 東京
開始位置 0: 東京都
開始位置 1: 京都
開始位置 4: 京都
```

## 規則

- 名前空間は `jp_aho_corasick` です。パターンは `std::vector<std::string>`、本文は `std::string_view`（いずれも UTF-8）です。
- 位置は、コードポイント単位の 0 始まりです。バイト数や書記素の数ではありません。
- 一致は重なるものも含め、すべて返します（`"aa"` は `"aaaa"` で 3 回）。
- 同じ内容のパターンを複数渡すと、それぞれ別の番号で一致します。
- 一致の並びは、開始位置の昇順、同じ開始位置ではパターン番号の昇順です。
- 空の本文は空の結果を返します。パターンが 0 件のオートマトンも、どの本文でも一致は 0 件です。
- 空のパターンは `std::invalid_argument` を投げます。
- 不正な UTF-8（不正な先頭バイト、続きのバイトの欠け、過長表現、サロゲート、U+10FFFF を超える値）は、パターンでも本文でも `std::invalid_argument` を投げます。
- 所有権は標準コンテナ（`std::vector`・`std::map`・`std::string`）だけで管理します。生ポインタと手動の `new`・`delete` は使いません。

## 注意点

- オートマトンは構築時に、パターンの全体を内部の木構造に登録します。パターンが非常に多い、または長い場合は、メモリの使用量が増えます。
- 分岐は `std::map` で持つため、1 文字の遷移は O(log k) です（k は子の数）。非常に大きな本文でも、本文の走査は 1 回です。
- `find_all` は `const` で、同じオートマトンを複数のスレッドから同時に読むことができます。構築は 1 スレッドで行ってください。
- 書記素（結合文字や絵文字の組）の境界は見ません。「か + 結合点」のような結合文字は、コードポイントの列として比べます。
- 正規化（合成済みの「é」と「e」+ 結合アクセントの同一視）は行いません。

## テスト

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_aho_corasick.cpp -o test_jp_aho_corasick
./test_jp_aho_corasick
```

テストは、古典例・重なる一致・接頭辞の関係・日本語の位置・重複パターン・不正な入力・乱数の入力（直接探索との比較）を検査し、検査件数と失敗件数を表示します。失敗が 1 件でもあれば非 0 で終了します。

CMake では `OLJ_JP_AHO_CORASICK_BUILD_TESTS`（既定 ON）でテストのビルドを切り替えます。
