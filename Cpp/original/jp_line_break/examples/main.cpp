#include <cstdio>
#include <string>

#include "jp_line_break.hpp"

/*
{
  "責務": { "print_points": "折り返し位置の添字の一覧を、見出しと一緒に標準出力に表示する" },
  "処理": ["各添字を10進数で表示する"],
  "引数": {
    "label": "表示の見出し",
    "points": "表示する添字の一覧"
  },
  "戻り値": [],
  "副作用": { "標準出力": "見出しと、各添字を表示する" }
}
*/
void print_points(const char* label, const std::vector<std::size_t>& points) {
    std::printf("%s:", label);
    for (const std::size_t p : points) {
        std::printf(" %zu", p);
    }
    std::printf("\n");
}

/*
{
  "責務": { "main": "折り返し判定の使用例を標準出力に表示する" },
  "処理": [
    "文字ごとの判定関数の結果を表示する",
    "文字列の折り返し位置の一覧を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "判定の結果と折り返し位置を表示する" }
}
*/
int main() {
    namespace jl = jp_line_break;

    // 文字ごとの判定: 句点の前では折り返さない
    std::printf("can_break_before(U+3002 。): %s\n", jl::can_break_before(U'。') ? "true" : "false");
    std::printf("can_break_after(U+300C 「): %s\n", jl::can_break_after(U'「') ? "true" : "false");

    // 文字の間の判定: 英数字どうしは折り返さない
    std::printf("can_break_between(a, b): %s\n", jl::can_break_between(U'a', U'b') ? "true" : "false");

    // 文字列の折り返し位置（添字は text[i-1] と text[i] の間）
    const std::u32string text = U"「日本語」の文章です。abc123";
    print_points("find_break_points", jl::find_break_points(text));

    return 0;
}
