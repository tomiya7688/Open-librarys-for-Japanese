# jp_crc8（C++17）

CRC-8（多項式 0x07）を、テーブルを使わずビット単位で計算する C++17 のヘッダライブラリです。
他のライブラリには依存しません。設計は `docs/libraries/jp-crc8.md` を参照してください。

## 仕様

| 項目 | 値 |
| --- | --- |
| 多項式 | 0x07（x^8 + x^2 + x + 1） |
| 初期値 | 0 |
| 入力反映 | なし |
| 出力反映 | なし |
| 最終 XOR | なし |
| 検査値 `"123456789"` | 0xF4 |

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `jp_crc8::crc8(data)` | `jp_crc8::巡回冗長検査8(data)` | バイト列の CRC-8 を返す |

- 引数は `std::string_view`、戻り値は `std::uint8_t` です。
- 空入力の戻り値は 0 です。
- 例外は投げません。

## 使い方

```cpp
#include <string_view>
#include "jp_crc8.hpp"

std::uint8_t crc = jp_crc8::crc8(std::string_view("123456789"));  // 0xF4
```

## 検証

- テスト: `tests/test_jp_crc8.cpp`（検査件数と失敗件数を表示し、失敗があれば非 0 で終了します）。
- 検査値 `"123456789"` は 0xF4 として照合しました。
- 1 バイト `0x01` の CRC が 0x07 になることも確認しています。
- ASan・UBSan 付きの g++ ビルドで実行します。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
    -Iinclude tests/test_jp_crc8.cpp -o test_jp_crc8 && ./test_jp_crc8
```

## CMake

| オプション | 既定値 | 内容 |
| --- | --- | --- |
| `OLJ_JP_CRC8_BUILD_TESTS` | ON | テストをビルドし、`add_test` に登録する |

ターゲット `olj_jp_crc8` はヘッダオンリーの INTERFACE ライブラリです。
