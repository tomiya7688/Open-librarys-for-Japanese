# jp_xxhash32

C++17 で使える、xxHash32 のハッシュ値を計算する小さなヘッダライブラリです。バイト列と seed から 32 ビットの値を返します。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-xxhash32 の設計書](../../../docs/libraries/jp-xxhash32.md) を正本とします。

## できること

- バイト列と seed から 32 ビットのハッシュ値を返す: `jp_xxhash32::xxhash32(data, seed)`（日本語の別名: `xxハッシュ32(data, seed)`）

入力は `std::string_view`、seed と戻り値は `std::uint32_t` です。例外は投げません。

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし
- 日本語の別名を使うため、UTF-8 の識別子を受け付けるコンパイラ（GCC・Clang など）

## 一番簡単な使い方

`include/jp_xxhash32.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_xxhash32.hpp"

#include <cstdint>
#include <string_view>

int main() {
    const std::uint32_t h = jp_xxhash32::xxhash32("abc", 0U);
    const std::uint32_t same = jp_xxhash32::xxハッシュ32("abc", 0U);
    return (h == same) ? 0 : 1;
}
```

## 値の仕様

- 公開仕様の xxHash32 に従います。素数 P1 から P5、4 レーンの初期化、16 バイト単位の混合、残りのバイト処理、最後の avalanche を行います。
- 乗算と加算はすべて `uint32_t` の modulo 2^32 で行います。符号付きの演算は使いません。
- 入力の長さは下位 32 ビットを使います。

## 検査の状況

- 空入力で seed が 0 のときの値 `0x02CC5D05` は、公開仕様の既知値と一致することを確かめています。
- それ以外の回帰用の値は、別に書いた参照実装で計算したものです。外部の検査値とは照合していません。

## テスト

CMake を使う場合は次のように実行します。

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build
```

`OLJ_JP_XXHASH32_BUILD_TESTS` は既定で ON です。テストを作らない場合は `-DOLJ_JP_XXHASH32_BUILD_TESTS=OFF` を指定します。

ASan と UBSan を付けて、直接ビルドすることもできます。

```sh
g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all -Iinclude tests/test_jp_xxhash32.cpp -o test_jp_xxhash32
./test_jp_xxhash32
```

## ファイル

- `include/jp_xxhash32.hpp`: ライブラリ本体（ヘッダだけで動きます）
- `tests/test_jp_xxhash32.cpp`: 検査プログラム
- `examples/main.cpp`: 使い方の例
- `CMakeLists.txt`: ビルドの定義
