#include "jp_rabin_karp.hpp"

#include <cstddef>
#include <iostream>
#include <optional>
#include <string_view>
#include <vector>

/*
{
  "責務": { "print_positions": "一致位置の列を、バイト単位の値として表示する" },
  "処理": ["位置を先頭から順に出力する", "空なら「一致なし」と出力する"],
  "引数": { "positions": "表示する一致位置の列" },
  "戻り値": {},
  "副作用": { "標準出力": "位置を 1 行に表示する" }
}
*/
void print_positions(const std::vector<std::size_t>& positions) {
    if (positions.empty()) {
        std::cout << "一致なし\n";
        return;
    }
    for (std::size_t i = 0; i < positions.size(); ++i) {
        if (i > 0) {
            std::cout << ", ";
        }
        std::cout << positions[i];
    }
    std::cout << "\n";
}

/*
{
  "責務": { "main": "日本語の文字列で find_all と find_first を使う例を表示する" },
  "処理": [
    "UTF-8 の文字列を用意する",
    "find_all で全ての一致位置をバイト単位で表示する",
    "find_first で最初の一致を表示する",
    "一致しない場合の結果も表示する"
  ],
  "引数": {},
  "戻り値": { "status": "正常終了なら 0" },
  "副作用": { "標準出力": "検索結果を表示する" }
}
*/
int main() {
    namespace rk = jp_rabin_karp;

    const std::string_view text = "東京都の京都、そして東京";
    const std::string_view pattern = "東京";

    std::cout << "全ての一致位置（バイト）: ";
    print_positions(rk::find_all(text, pattern));

    const std::optional<std::size_t> first = rk::find_first(text, pattern);
    if (first.has_value()) {
        std::cout << "最初の一致位置（バイト）: " << *first << "\n";
    } else {
        std::cout << "最初の一致位置（バイト）: なし\n";
    }

    std::cout << "「大阪」の一致: ";
    print_positions(rk::find_all(text, "大阪"));

    return 0;
}
