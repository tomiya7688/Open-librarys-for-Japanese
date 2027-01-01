# jp_geohash

C++17 で使える、ジオハッシュ（base32）の符号化と復号のヘッダライブラリです。緯度・経度を文字列に変換し、文字列から中心点と誤差の範囲を求めます。

このライブラリは Open-librarys-for-Japanese の `original` として、このリポジトリ内で実装しています。設計は [jp-geohash の設計書](../../../docs/libraries/jp-geohash.md) を正本とします。

## できること

- 緯度・経度と文字数から、ジオハッシュの文字列を作る: `geohash_encode(latitude, longitude, precision)`（日本語の別名は `ジオハッシュ_符号化(...)`）
- 文字列から、セルの中心点と緯度・経度の誤差の半幅を得る: `geohash_decode(hash)`（日本語の別名は `ジオハッシュ_復号(hash)`）

## 必要環境

- C++17 以上
- 標準ライブラリのみ
- 外部依存なし

## 一番簡単な使い方

`include/jp_geohash.hpp` を自分のプロジェクトへ置き、include します。

```cpp
#include "jp_geohash.hpp"

int main() {
    namespace gh = jp_geohash;

    std::string hash = gh::geohash_encode(42.6, -5.6, 5);   // "ezs42"
    gh::GeohashPoint p = gh::geohash_decode(hash);           // 中心点と誤差の半幅
    // 真の緯度は p.latitude ± p.latitude_error の範囲にある
}
```

## 規則

- 名前空間は `jp_geohash` です。
- 緯度は -90 から 90、経度は -180 から 180 に限ります。範囲外と NaN は `std::invalid_argument` を投げます。
- 文字数（精度）は 1 から 12 に限ります。範囲外は `std::invalid_argument` を投げます。
- ビットは経度から始め、経度と緯度を交互に二分します。各区間の中点以上なら 1、未満なら 0 とします。
- 文字表は標準の小文字の base32（`0123456789bcdefghjkmnpqrstuvwxyz`）です。`a`、`i`、`l`、`o` は含みません。
- 復号は文字表にない文字（大文字を含む）と、空の文字列、13 文字以上を `std::invalid_argument` で拒否します。
- 復号結果の `GeohashPoint` は、中心点（`latitude`、`longitude`）と誤差の半幅（`latitude_error`、`longitude_error`）を持ちます。真の値は中心から誤差の半幅以内にあります。
- 精度が上がるほど誤差の半幅は小さくなります。

## 計算量

- `geohash_encode` / `geohash_decode`: 文字数に比例する（O(精度)）

## 対象外

- 近傍のセル（隣接する 8 方向のハッシュ）の計算は実装していません。
- 大文字の入力の受け付けは実装していません。
- 地球上の距離の計算（ハバースイン公式など）は実装していません。

## テスト

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

テストは次を確かめます。

- 既知の例（`ezs42`、`u4pruydqqvj`、`s00000`）の符号化結果が一致する
- 乱数の点で、符号化と復号の往復で元の点が誤差の範囲内に入り、中心点を符号化すると同じ文字列に戻る（精度 1 から 12）
- 精度が上がるほど誤差の半幅が小さくなる
- 境界の値（緯度 ±90、経度 ±180）が範囲内として受け付けられる
- 緯度・経度の範囲外と NaN、文字数の範囲外で `std::invalid_argument` が投げられる
- 空の文字列、13 文字以上、文字表にない文字で `std::invalid_argument` が投げられる
- 日本語の別名が英語名と同じ結果を返す

ASan・UBSan 付きでも実行できます。

```sh
g++ -std=c++17 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -Iinclude tests/test_jp_geohash.cpp -o test_jp_geohash
./test_jp_geohash
```

## 出典

- Niemeyer, G. "geohash.org" (2008) の公開されたジオハッシュの方式

出典の方式の説明だけから手順を自前で書いています。既存の実装のコードは読んでいません。
