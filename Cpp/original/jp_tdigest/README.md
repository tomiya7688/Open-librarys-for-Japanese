# jp_tdigest

C++17 で使える、数値の列を少ない記憶量で要約し、分位点（中央値や 99 パーセンタイルなど）を近似して求める t-digest のヘッダライブラリです。

大量のレイテンシーや文字数などの分布を、全データを保持せずに表したいときに使います。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。出典は Dunning & Ertl, "Computing Extremely Accurate Quantiles Using t-Digests" (2019) で、式と手順は出典の説明から自前で実装しています。

## 使い方

`include/jp_tdigest.hpp` を取り込むだけで使えます（ヘッダのみ）。

```cpp
#include "jp_tdigest.hpp"

jp_tdigest::tdigest digest(100.0);  // 圧縮度（既定値は 100）
for (double v : samples) {
    digest.add(v);
}
double p50 = digest.quantile(0.50);
double p99 = digest.quantile(0.99);
```

### 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `tdigest(compression=100)` | class | 値を追加して要約するクラス |
| `tdigest::add(value)` | void | 値を 1 つ追加する（NaN と無限大は `std::invalid_argument`） |
| `tdigest::quantile(q)` | double | 分位点 q（0.0〜1.0）の近似値。データが無ければ `std::logic_error` |
| `tdigest::count()` | std::size_t | 追加された値の総数 |
| `tdigest::centroid_count()` | std::size_t | マージ後の重心の数（要約のサイズの目安） |

## 注意点

- `compression` は 1 以上の有限の値です。0 以下、NaN、無限大は `std::invalid_argument` になります。
- `q` は 0.0 以上 1.0 以下です。範囲外または NaN は `std::invalid_argument` になります。
- `add` に NaN や無限大を渡すと `std::invalid_argument` になります。その値は取り込まれません。
- 値を 1 つも追加していない要約で `quantile` を呼ぶと `std::logic_error` になります。
- `quantile` の結果は近似値です。中央付近は精度が高く、両端も比較的精度が高くなります。誤差はデータの分布と `compression` に依存します。`compression` を大きくすると精度が上がり、重心の数も増えます。
- 値は内部で一時的にためられ、閾値に達したときや `quantile`・`centroid_count` を呼んだときにまとめて取り込まれます。
- 同じ `tdigest` を複数のスレッドから同時に使う場合は、外側で排他制御をしてください。
- 所有権は標準コンテナ（`std::vector`）だけで管理し、生ポインタや手動のメモリ管理は使いません。

## 検査

```sh
cd Cpp/original/jp_tdigest
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_tdigest.cpp -o /tmp/jp_tdigest_test
/tmp/jp_tdigest_test
```

CMake を使う場合は次のとおりです。テストは既定で有効で、`-DOLJ_JP_TDIGEST_BUILD_TESTS=OFF` で無効にできます。

```sh
cmake -S Cpp/original/jp_tdigest -B build/jp_tdigest
cmake --build build/jp_tdigest
ctest --test-dir build/jp_tdigest
```

テストは、一様乱数（固定 seed）の分位点が真の値に近いこと、単一の値、同じ値の繰り返し、不正な引数の例外を検査します。
