# jp_skip_list（C++17）

確率的な多段の連結リストで、順序を保った辞書を作る Skip List のヘッダライブラリです。平衡木は使いません。

## 要約

- `include/jp_skip_list.hpp` の 1 ファイルだけで使えます（ヘッダのみ）。
- `jp_skip_list::skip_list<K, V>` が、挿入・検索・削除を平均的に対数時間で行います。
- 出典は Pugh, "Skip Lists: A Probabilistic Alternative to Balanced Trees" (1990) です。

## 使い方

```cpp
#include "jp_skip_list.hpp"

jp_skip_list::skip_list<int, std::string> dict(42);  // seed は省略できる
dict.insert(10, "じゅう");          // true（新規）
dict.insert(10, "とお");            // false（値を置き換えた）
if (std::string* v = dict.find(10)) {
    // *v は "とお"
}
dict.erase(10);                     // true（削除した）
```

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `skip_list<K, V>(seed=0)` | class | 順序付きの辞書を作る |
| `insert(key, value)` | bool | 挿入する。既にあれば値を置き換えて false |
| `find(key)` | V* | 値を指す。無ければ nullptr |
| `erase(key)` | bool | 削除する。見つかれば true |
| `size()` | std::size_t | 要素の数 |
| `for_each(f)` | void | キーの昇順に f(key, value) を呼ぶ（読み取り専用） |

## 注意点

- `K` は `operator<` で比較できる型です。`V` は既定構築と代入ができる型です。
- `find` の戻り値は借用です。`insert` や `erase` の後は、指していた先が無効になる場合があります。
- `for_each` の中で辞書を変更しないでください。
- 所有権は `std::unique_ptr` で管理します。生の `new` と `delete` は使いません。
- コピーと移動はできません。辞書は作った場所で使ってください。
- 段の数は最大 32 です。乱数は seed で決まるため、同じ seed と同じ操作列なら同じ結果になります。
- 破棄は反復で行うため、要素が多くても深い再帰は起きません。
- 平均的な計算量は O(log n) ですが、最悪の場合は保証しません（乱数に依存します）。

## 検査

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/test_jp_skip_list.cpp -o <出力先の実行ファイル>
<出力先の実行ファイル>
```

または CMake で `jp_skip_list_test` を作り、実行します。検査は std::map との突き合わせを含み、失敗があれば非 0 で終了します。
