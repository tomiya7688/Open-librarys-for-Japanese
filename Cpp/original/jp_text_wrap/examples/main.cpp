#include <cstdio>
#include <string>
#include <vector>

#include "jp_text_wrap.hpp"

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
  "責務": { "main": "表示幅と折り返し位置の使用例を標準出力に表示する" },
  "処理": [
    "文字ごとの表示幅を表示する",
    "文字列の表示幅を表示する",
    "幅を指定して折り返し位置の一覧を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "表示幅と折り返し位置を表示する" }
}
*/
int main() {
    namespace jtw = jp_text_wrap;

    // 文字ごとの表示幅
    std::printf("display_width(U'A') = %d\n", jtw::display_width(U'A'));
    std::printf("display_width(U'あ') = %d\n", jtw::display_width(U'あ'));

    // 文字列の表示幅（半角 1・全角 2）
    std::printf("display_width(U\"Aあ\") = %d\n", jtw::display_width(std::u32string(U"Aあ")));

    // 幅 4 で「あいう」を折り返す（「あい」「う」）
    print_points("wrap_positions(あいう, 4)", jtw::wrap_positions(U"あいう", 4));

    // 幅 6 で混在の文字列を折り返す
    print_points("wrap_positions(日本語ABC テスト, 6)",
                 jtw::wrap_positions(U"日本語ABC テスト", 6));
    return 0;
}
