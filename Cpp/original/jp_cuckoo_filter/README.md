# jp_cuckoo_filter（C++17）

削除ができる近似所属判定（Cuckoo フィルタ）のヘッダライブラリです。偽陽性はありますが、偽陰性はありません。

設計書: [docs/libraries/jp-cuckoo-filter.md](../../../docs/libraries/jp-cuckoo-filter.md)

## 使い方

`include/jp_cuckoo_filter.hpp` を読み込むだけで使えます。

```cpp
#include "jp_cuckoo_filter.hpp"

jp_cuckoo_filter::cuckoo_filter filter(1000, 12, 1);  // 容量, 指紋のビット数, seed
filter.insert("利用者-A");                             // 追加（満杯なら false）
filter.contains("利用者-A");                           // 含まれる可能性があれば true
filter.erase("利用者-A");                              // 削除（見つかれば true）
```

### 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `cuckoo_filter(capacity, fingerprint_bits=8, seed=0)` | - | 容量と指紋の長さを指定して作る |
| `insert(key)` | bool | 追加する。満杯の時は false |
| `contains(key)` | bool | 含まれるかを判定する（偽陽性あり） |
| `erase(key)` | bool | 削除する。見つかれば true |
| `size()` | 件数 | 格納している指紋の数 |
| `slot_count()` | 枠数 | 確保した枠の総数 |
| `fingerprint_bits()` | ビット数 | 指紋の長さ |

## 規則

- `capacity` は 1 以上、`fingerprint_bits` は 1〜16 です。範囲外は `std::invalid_argument` を投げます。
- 実際の枠数は、容量を 4 で割った値以上の 2 の冪に丸めた値 × 4 です。
- 最大 500 回の押し出しで入らなければ `insert` は false を返し、既存の要素は失いません。
- ハッシュは自前の 64 ビット混合関数を使い、`seed` で決まります。同じ `seed` と同じ入力なら同じ結果です。
- 所有権は `std::vector` だけで管理します。生ポインタや手動のメモリ管理は使いません。

## 注意点

- **偽陽性はあります。** 追加していないキーでも `contains` が true になることがあります。指紋が長いほど偽陽性は減ります（8 ビットでは数％、16 ビットでは 0.1％ 未満が目安です）。
- **追加していないキーの削除に注意してください。** 指紋が一致する別のキーを消すことがあります。削除するのは、追加したキーだけにしてください。
- **同じキーを複数回入れると、その回数分格納されます。** 削除も 1 回につき 1 つだけ消えます。
- **満杯に近づくと `insert` が失敗します。** 余裕をもって容量を見積もってください。
- **指紋が 1 ビットの時は、指紋の値が 1 つだけになります。** 偽陽性が非常に多くなるため、実用には向きません。
- 乱数の初期状態は `seed` から決まるため、同じ操作列の結果は再現します。

## ビルドと検査

```sh
cmake -S . -B build -DOLJ_JP_CUCKOO_FILTER_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

手元で直接ビルドする場合は次のとおりです。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_cuckoo_filter.cpp -o test_jp_cuckoo_filter
./test_jp_cuckoo_filter
```

テストは検査件数と失敗件数を表示し、失敗が 1 件でもあれば非 0 で終了します。
