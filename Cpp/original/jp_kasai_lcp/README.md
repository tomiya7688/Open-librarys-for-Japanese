# jp_kasai_lcp（C++17）

接尾辞配列から、隣接する接尾辞の最長共通接頭辞（LCP）配列を線形時間で求めるヘッダのみのライブラリです。設計は `docs/libraries/jp-kasai-lcp.md` にあります。

## 使い方

```cpp
#include "jp_kasai_lcp.hpp"
#include <string>
#include <vector>

std::string text = "banana";
std::vector<std::size_t> sa = {5, 3, 1, 0, 4, 2};  // jp_suffix_array などで作った接尾辞配列
std::vector<std::size_t> lcp = jp_kasai_lcp::kasai_lcp(text, sa);
// lcp[0] = 0、lcp[i] は sa[i] と sa[i-1] の接尾辞の一致長
```

## 公開する関数

- `kasai_lcp(std::string_view text, const std::vector<std::size_t>& suffix_array)`: LCP 配列を `std::vector<std::size_t>` で返します。

## 例外

- 接尾辞配列の長さが `text` と違う、範囲外の位置がある、重複がある場合は `std::invalid_argument` を投げます。
- 検査は接尾辞配列が位置の順列であることだけを確かめます。接尾辞として正しい並びかどうかは確かめません。

## 検査

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude -I../jp_suffix_array/include tests/test_jp_kasai_lcp.cpp -o test && ./test
```

テストは種を固定した乱数で 300 件を、総当たりの一致長と比べます。NUL と 0xFF を含むバイト列も検査します。
