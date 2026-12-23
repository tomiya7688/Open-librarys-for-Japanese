# jp_bloom_filter（C++17）

Bloom フィルタで、文字列が集合に含まれるかを偽陽性ありで判定するヘッダーオンリーのライブラリです。偽陰性は起きません。

設計の詳細は `docs/libraries/jp-bloom-filter.md` を参照してください。

## 使い方

```cpp
#include "jp_bloom_filter.hpp"

jp_bloom_filter::bloom_filter filter(1024, 4); // ビット数 m、ハッシュの個数 k
filter.insert("東京都");
filter.possibly_contains("東京都"); // true（追加した文字列は必ず true）
filter.possibly_contains("京都府"); // 含まれないなら false（true なら偽陽性の可能性あり）
filter.expected_false_positive_rate(3); // 3 件入れたときの偽陽性率の近似値
```

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `insert(bytes)` | void | 文字列（UTF-8 のバイト列）を追加する |
| `possibly_contains(bytes)` | bool | 含まれる可能性があれば true |
| `expected_false_positive_rate(n)` | double | n 件を入れたときの偽陽性率の近似 `(1 - e^{-kn/m})^k` |

## 仕様

- ビット数 `m` と個数 `k` は 1 以上。0 のときは `std::invalid_argument` を投げます。
- ハッシュは FNV-1a（64 ビット）を 2 つの種で使い、二重ハッシュで k 個のビット位置を作ります。
- ビット配列は `std::vector<std::uint64_t>` で持ちます。生ポインタの確保・解放はしません。

## 出典

Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors" (1970)。偽陽性率の式は標準的な近似です。

## ビルドとテスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

テストを作らない場合は `-DOLJ_JP_BLOOM_FILTER_BUILD_TESTS=OFF` を指定します。
