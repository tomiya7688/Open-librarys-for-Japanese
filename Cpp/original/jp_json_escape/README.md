# jp_json_escape

C++17 で使える、日本語を保ったまま文字列を JSON の文字列の形にエスケープする小さなヘッダライブラリです。

日本語（UTF-8 の多バイト文字）は `\u` の形に変えず、そのまま残します。直すのは引用符・円記号・制御文字だけです。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-json-escape の設計書](../../../docs/libraries/jp-json-escape.md) を正本とします。

## できること

- 引用符なしでエスケープする: `escape_json_string(text)`
- エスケープし、前後に引用符を付ける: `quote_json_string(text)`

どちらも名前空間 `jp_json_escape` にあり、引数は `std::string_view` です。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_json_escape.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_json_escape.hpp"

#include <string>

int main() {
    namespace jj = jp_json_escape;

    std::string a = jj::escape_json_string("あいう");   // あいう（そのまま）
    std::string b = jj::quote_json_string("say \"hi\""); // "say \"hi\""
    std::string c = jj::quote_json_string("");           // ""（2 文字の引用符）
}
```

## エスケープの規則

| 入力 | 出力 |
| --- | --- |
| `"`（引用符） | `\"` |
| `\`（円記号） | `\\` |
| 改行（0x0A） | `\n` |
| 復帰（0x0D） | `\r` |
| タブ（0x09） | `\t` |
| バックスペース（0x08） | `\b` |
| 改頁（0x0C） | `\f` |
| そのほかの 0x00〜0x1F | `\u00XX`（XX は小文字の 16 進 2 桁。例: 0x01 は `\u0001`） |
| 0x7F | そのまま |
| UTF-8 の多バイト文字（日本語など） | そのまま |

## 注意点

- 不正な UTF-8 は検査しません。バイトはそのまま残します。
- 入力は `string_view` の長さの範囲だけを読みます。終端の NUL 文字は探しません。
- 戻り値は新しい `std::string` です。入力は変更しません。

## テスト

```bash
cmake -S Cpp/original/jp_json_escape -B build/jp_json_escape -DOLJ_JP_JSON_ESCAPE_BUILD_TESTS=ON
cmake --build build/jp_json_escape
ctest --test-dir build/jp_json_escape --output-on-failure
```

サンプルは `examples/main.cpp` にあります。
