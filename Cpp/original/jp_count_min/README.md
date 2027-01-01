# jp_count_min

C++17 で使える、Count-Min Sketch による頻度推定の小さなヘッダライブラリです。大量の要素を全件保持せず、幅 × 深さの固定サイズの表で出現回数を推定します。推定値は真の回数以上になります（過大評価のみ）。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-count-min の設計書](../../../docs/libraries/jp-count-min.md) を正本とします。

## できること

- 幅と深さを決めて空のスケッチを作る: `count_min_new(width, depth)`（日本語の別名は `カウントミン_作成(width, depth)`）
- 要素を指定回数だけ加算する: `count_min_add(sketch, item, count = 1)`（日本語の別名は `カウントミン_加算`）
- 要素の出現回数の推定値を返す: `count_min_estimate(sketch, item)`（日本語の別名は `カウントミン_推定`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_count_min.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_count_min.hpp"

int main() {
    namespace cm = jp_count_min;

    cm::CountMin sketch = cm::count_min_new(1024, 4);  // 幅 1024、深さ 4
    cm::count_min_add(sketch, "りんご");
    cm::count_min_add(sketch, "りんご", 2);
    std::uint64_t n = cm::count_min_estimate(sketch, "りんご");  // 3 以上（衝突がなければ 3）
}
```

## 規則

- 名前空間は `jp_count_min` です。要素はバイト列（`std::string_view`）として扱います。UTF-8 の文字列もそのままバイト列として数えます。
- 推定値は真の回数以上になります。衝突が多いと実際より大きくなりますが、小さくなることはありません。
- 幅と深さは 1 以上です。0 を渡すと `std::invalid_argument` を投げます。幅と深さの積が `size_t` を超える場合も同じです。
- 計数が `uint64_t` の上限を超える加算は `std::overflow_error` を投げます。この場合、表は変更されません。
- `count` に 0 を渡すと何もしません。
- 計数表の大きさが幅と深さの積と合わない `CountMin` を渡すと、`std::invalid_argument` を投げます。
- 行ごとのハッシュは 64 ビットの乗算系ハッシュを使います。要素の基礎ハッシュは FNV-1a です。

## 計算量と使用メモリ

- 加算と推定: 深さに比例する（要素数に依存しない）
- メモリ: 幅 × 深さ × 8 バイト（要素数に依存しない）

## 対象外

- 要素の削除や、減算による取り消しには対応していません。
- 誤差の上限を自動で決める機能はありません。幅と深さは利用者が決めます。
- 乱数による種の変更はしていません。同じ入力には常に同じ結果を返します。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 乱数の入力で、推定が真の回数以上になる（幅を狭くして衝突を多く起こす）
- 幅が十分に広い時は、正確な回数を返す
- 回数 0 の加算は変更せず、既定の回数は 1 である
- 幅、深さ、または積が不正な時に `std::invalid_argument` が投げられる
- 計数表の大きさが合わない時に `std::invalid_argument` が投げられる
- 計数の上限超えで `std::overflow_error` になり、表が変わらない
- 日本語の別名が英語名と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_count_min.cpp -o test_jp_count_min
./test_jp_count_min
```

## 出典

- Cormode, G., & Muthukrishnan, S. "An improved data stream summary: the count-min sketch and its applications" (2005)

出典の手法の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
