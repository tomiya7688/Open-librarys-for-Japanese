# jp_reservoir_sample

C++17 で使える、一度しか読めない列から一様な確率で k 件を抽出するリザーバーサンプリングの小さなヘッダライブラリです。

全件を保存できないストリーム（ファイルの行、ログ、受信データなど）から、標本を 1 回の走査で選びたいときに使います。アルゴリズムは Vitter, "Random sampling with a reservoir" (1985) のアルゴリズム R です。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-reservoir-sample の設計書](../../../docs/libraries/jp-reservoir-sample.md) を正本とします。

## できること

- 要素を 1 件ずつ与える: `reservoir_sampler<T>::offer(item)`
- 現在の標本を読む: `reservoir_sampler<T>::sample()`
- 標本の大きさ k と乱数の種で作る: `reservoir_sampler<T>(k, seed)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ（`std::vector` と `std::mt19937_64`）
- 外部依存なし。生ポインタの `new` / `delete` は使いません

## 一番簡単な使い方

`include/jp_reservoir_sample.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_reservoir_sample.hpp"

#include <cstdint>
#include <string>

int main() {
    // 5 件の標本を、種 2026 で作る
    jp_reservoir_sample::reservoir_sampler<std::string> sampler(5, 2026);
    sampler.offer("東京");
    sampler.offer("大阪");
    // 現在の標本（ここでは 2 件とも入っている）
    const auto &sample = sampler.sample();
}
```

## 規則

- 名前空間は `jp_reservoir_sample` です。
- `k` が 0 のときは `std::invalid_argument` を投げます。
- 件数が k 以下のときは、全部がそのまま標本になります。
- 件数が k を超えると、各要素が標本に残る確率は、どの位置でも k / 件数 で一様です。
- 乱数は `std::mt19937_64` を seed で作るので、同じ種と同じ入力列なら、同じ標本になります。
- 所有権は `std::vector` だけを使います。

## 注意

- `sample()` が返す参照は、次に `offer` を呼ぶと内容が変わることがあります。必要なら値をコピーしてください。
- 乱数の一様化は、`std::uniform_int_distribution` を使わず、棄却法で自前に行っています。これは、実装ごとに結果が違う問題を避けて、同じ種で同じ標本を得るためです。
- `offer` は、標本の追加で `std::vector` のメモリを確保することがあります。そのときに `std::bad_alloc` を投げる場合があります。

## 対象外

- 重み付きのリザーバーサンプリング（A-Res、A-ExpJ など）
- 複数の標本を並列に作るための合成（merge）
- 標本の大きさを途中で変えること

## テスト

```sh
cmake -S . -B build -DOLJ_JP_RESERVOIR_SAMPLE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

テストでは、次を確認しています。

- k が 0 のとき例外になること
- 件数が k 以下のとき、全部がそのまま標本になること
- 標本が k 件で、重複のない入力の要素だけからなること
- 同じ種で同じ標本になること
- 長い列で各要素の抽出の割合がおおよそ一様になること（固定の種で確認）
