# jp_lzw（C++17）

LZW 方式の可逆圧縮（符号化と復号）を行う C++17 のヘッダライブラリです。

## 要約

- 符号化 `lzw_encode` と復号 `lzw_decode` の 2 つの関数を提供します。
- 初期辞書は 1 バイトの 256 語で、新しい語は符号 256 から登録します。
- 辞書の上限は 4096 語（符号 4095 まで）です。上限に達すると新しい語は登録せず、リセットもしません。
- 日本語の別名 `LZW符号化` と `LZW復号` も同じ内容で使えます。

## 使い方

```cpp
#include "jp_lzw.hpp"

std::vector<std::uint16_t> codes = jp_lzw::lzw_encode("TOBEORNOTTOBEORTOBEORNOT");
std::string text = jp_lzw::lzw_decode(codes);
```

日本語の別名を使う場合は次のように書きます。

```cpp
auto codes = jp_lzw::LZW符号化("TOBEORNOTTOBEORTOBEORNOT");
auto text = jp_lzw::LZW復号(codes);
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `lzw_encode(data)` | `LZW符号化` | バイト列を符号（`std::uint16_t`）の列にする |
| `lzw_decode(codes)` | `LZW復号` | 符号の列を元のバイト列に戻す |

## エラー

- 辞書に無い符号が含まれると `std::invalid_argument` を投げます。
- 上の例外以外は投げません。

## ビルドとテスト

```sh
cmake -S Cpp/original/jp_lzw -B build/jp_lzw
cmake --build build/jp_lzw
ctest --test-dir build/jp_lzw
```

テストを外す場合は `-DOLJ_JP_LZW_BUILD_TESTS=OFF` を指定します。

単独で検査する場合は次のコマンドを使います。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
    -Iinclude tests/test_jp_lzw.cpp -o /tmp/claude-0/scratch_cm/test_jp_lzw
```

## 関連

- 設計書: [docs/libraries/jp-lzw.md](../../../docs/libraries/jp-lzw.md)
