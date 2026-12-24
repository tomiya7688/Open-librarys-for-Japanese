#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_rle.hpp"

/*
{
  "責務": { "print_runs": "（値, 長さ）の列を、1 行ずつ標準出力へ表示する" },
  "処理": [
    "各 run の値と長さを 1 行ずつ表示する"
  ],
  "引数": {
    "runs": "表示する（値, 長さ）の列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "run の値と長さを表示する" },
  "例外": {},
  "補足": ["値が char のため、文字として表示する"]
}
*/
void print_runs(const std::vector<jp_rle::run<char>>& runs) {
    for (const auto& r : runs) {
        std::printf("value '%c' x %zu\n", r.first, r.second);
    }
}

/*
{
  "責務": { "demo_text": "文字列を符号化して表示し、復号して元の文字列に戻ることを確かめる" },
  "処理": [
    "文字列を char の列にする",
    "日本語の別名 ランレングス符号化 で符号化し、run を表示する",
    "日本語の別名 ランレングス復号 で復号し、元の文字列と一致するかを表示する"
  ],
  "引数": {
    "text": "符号化する文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "run の一覧と、往復一致の結果を表示する" },
  "例外": {
    "std::invalid_argument": "復号する run の長さに 0 があれば投げる（この例では起きない）"
  },
  "補足": ["rle_encode と rle_decode を使う場合も同じ結果になる"]
}
*/
void demo_text(const std::string& text) {
    const std::vector<char> data(text.begin(), text.end());
    const auto runs = jp_rle::ランレングス符号化(data);
    print_runs(runs);
    const std::vector<char> restored = jp_rle::ランレングス復号(runs);
    std::printf("round trip: %s\n", restored == data ? "ok" : "NG");
}

/*
{
  "責務": { "demo_bytes": "バイト列を符号化し、復号して元の列に戻ることを確かめる" },
  "処理": [
    "std::uint8_t の列を rle_encode で符号化し、run の数を表示する",
    "rle_decode で復号し、元の列と一致するかを表示する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "標準出力": "run の数と往復一致の結果を表示する" },
  "例外": {},
  "補足": ["値の型が std::uint8_t でも同じ関数を使える"]
}
*/
void demo_bytes() {
    const std::vector<std::uint8_t> data = {0, 0, 0, 255, 255, 1};
    const auto runs = jp_rle::rle_encode(data);
    std::printf("uint8 runs: %zu\n", runs.size());
    std::printf("round trip: %s\n", jp_rle::rle_decode(runs) == data ? "ok" : "NG");
}

int main() {
    demo_text("aaabccdddd");
    demo_bytes();
    return 0;
}
