# jp_murmur3（C++17）

バイト列の 32 ビット MurmurHash3（x86_32）を計算する、C++17 のヘッダオンリーライブラリです。
設計の詳細は [docs/libraries/jp-murmur3.md](../../../docs/libraries/jp-murmur3.md) を参照してください。

## 注意: 暗号学的な強度はありません

このハッシュ関数は**非暗号学的**です。パスワードの保存、署名、改ざん検知、乱数の代わりなどの
セキュリティ用途には使わないでください。ハッシュテーブルや分散の振り分けなど、
値の偏りを小さくしたい用途向けです。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `jp_murmur3::murmur3_32(data, seed)` | `jp_murmur3::MurmurHash3_32` | 32 ビットの値を返す |

- `data` は `std::string_view`、`seed` は `std::uint32_t` です。
- 例外は投げません。
- 読み出しは 4 バイトずつのリトルエンディアンで、アドレスの整列に依りません。

## 使い方

```cpp
#include <cstdint>
#include <string_view>

#include "jp_murmur3.hpp"

std::uint32_t h = jp_murmur3::murmur3_32("hello", 0);
std::uint32_t same = jp_murmur3::MurmurHash3_32("hello", 0);  // h と同じ値
```

`include` ディレクトリをインクルードパスに追加して使います。CMake では
`olj_jp_murmur3` をリンクしてください。

## ビルドとテスト

```sh
cmake -S . -B build -DOLJ_JP_MURMUR3_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

`OLJ_JP_MURMUR3_BUILD_TESTS` の既定値は `ON` です。テストを作らない場合は `OFF` にします。

## ファイル構成

- `include/jp_murmur3.hpp`: ライブラリ本体（ヘッダのみ）
- `tests/test_jp_murmur3.cpp`: 既知のテストベクトルと性質の検査
- `examples/main.cpp`: 使い方の例
- `CMakeLists.txt`: インターフェースライブラリ、例、テストの定義
