# jp_count_min_sketch

C++17 で使える、Count-Min Sketch による文字列の出現回数の近似ライブラリです。少ないメモリで多くの文字列を数え、推定値は真の出現回数以上になります。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-count-min-sketch の設計書](../../../docs/libraries/jp-count-min-sketch.md) を正本とします。

## できること

- 文字列の出現回数を加える: `count_min_sketch::add(bytes, count)`
- 文字列の出現回数の推定値を返す（真の値以上）: `count_min_sketch::estimate(bytes)`
- 幅と深さを指定して表を作る: `count_min_sketch(width, depth)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。ハッシュは FNV-1a の 64 ビット版を、行ごとに種を変えて使います

## 一番簡単な使い方

`include/jp_count_min_sketch.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_count_min_sketch.hpp"

#include <cstdint>

int main() {
    jp_count_min_sketch::count_min_sketch sketch(1024, 4);

    sketch.add("東京", 3);
    sketch.add("東京", 1);

    std::uint64_t n = sketch.estimate("東京"); // 4 以上（衝突が無ければ 4）
    std::uint64_t m = sketch.estimate("京都"); // 0 以上（衝突が無ければ 0）
}
```

## 規則

- `width` と `depth` は 1 以上です。0 を渡すと `std::invalid_argument` を送出します。
- `width * depth` が `std::size_t` に収まらないときは `std::length_error` を送出します。
- 推定値は真の出現回数以上になります。過小にはなりません。
- 計数値は `UINT64_MAX` で飽和します。溢れて小さい値に戻ることはありません。
- 所有権は `std::vector` だけで持ち、生ポインタの `new` / `delete` は使いません。

## 誤差の目安

幅を `w`、深さを `d`、総件数を `N` とすると、誤差が `(e / w) * N` を超える確率はおおむね `e^-d` 以下です。幅を広げると誤差が小さくなり、深さを増やすと超える確率が下がります。

## ビルドとテスト

CMake の場合は次のように、テストのオプションを切り替えられます。

```bash
cmake -S . -B build -DOLJ_JP_COUNT_MIN_SKETCH_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

コンパイラで直接テストを実行する場合:

```bash
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_count_min_sketch.cpp -o test_cms && ./test_cms
```

## ファイル構成

- `include/jp_count_min_sketch.hpp`: ライブラリ本体（ヘッダーのみ）
- `tests/test_jp_count_min_sketch.cpp`: テスト
- `examples/main.cpp`: 使い方の例
- `CMakeLists.txt`: CMake の設定（`OLJ_JP_COUNT_MIN_SKETCH_BUILD_TESTS` で、テストのビルドを切り替える）
