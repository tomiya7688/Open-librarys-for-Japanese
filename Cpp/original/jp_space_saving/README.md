# jp_space_saving

C++17 で使える、Space-Saving 法による頻出要素の近似カウンタの小さなヘッダライブラリです。文字列の頻出上位 k 件を、固定のメモリで近似して数えます。外部の辞書や形態素解析は使いません。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-space-saving の設計書](../../../docs/libraries/jp-space-saving.md) を正本とします。

## できること

- 要素を 1 件追加する: `space_saving<T>::add(item)`
- 頻度の高い順の上位 k 件を、推定値つきで返す: `space_saving<T>::top(k)`
- 要素の推定出現回数を返す（未登録は 0）: `space_saving<T>::count(item)`

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし。所有権は標準コンテナだけで管理し、生ポインタは使いません

## 一番簡単な使い方

`include/jp_space_saving.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_space_saving.hpp"

#include <string>

int main() {
    jp_space_saving::space_saving<std::string> ss(3);  // 容量 3
    ss.add("東京");
    ss.add("大阪");
    ss.add("東京");

    auto top = ss.top(2);      // {("東京", 2), ("大阪", 1)}
    std::size_t n = ss.count("東京");  // 2
}
```

## 規則

- 名前空間は `jp_space_saving` です。要素の型 `T` は、コピー可能で `operator<` が使えること。
- 容量 `capacity` は 1 以上です。0 を渡すと `std::invalid_argument` を投げます。
- 容量の範囲で登録できる要素は、容量までです。満杯のときに新しい要素が来たら、推定回数が最小の要素を置き換え、その回数 + 1 を新しい要素の推定回数にします。
- 推定値は真の出現回数以上になります（過大推定のみ）。
- `top(k)` は推定回数の降順に並べます。同点は要素の比較演算子（`operator<`）で小さい方を先にします。再現可能にするためです。
- `top(0)` は空の列を返します。登録数が k より少なければ、全件を返します。
- 容量の外へ出た要素の `count` は 0 になります。

## 対象外

- 容量の誤差の範囲（置き換えたときの誤差の上限）は返しません。
- 要素の削除、結合（マージ）、容量の変更は行いません。
- 並列の追加（スレッドの安全性）は保証しません。

## テスト

```sh
cd Cpp/original/jp_space_saving
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_space_saving.cpp -o test_jp_space_saving
./test_jp_space_saving
```

CMake では `OLJ_JP_SPACE_SAVING_BUILD_TESTS`（既定で ON）でテストを作ります。
