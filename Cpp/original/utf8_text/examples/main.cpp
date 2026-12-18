#include <iostream>
#include <string>

#include "utf8_text.hpp"

/*
{
  "責務": { "main": "文字数と表示幅を、表の列揃えの例として標準出力に表示する" },
  "処理": [
    "日本語と ASCII が混ざった文字列を並べる",
    "各文字列の文字数と表示幅を求める",
    "表示幅を使って右側に空白を詰め、列を揃えて表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "文字数と表示幅の一覧を表示する" }
}
*/
int main() {
    namespace u = olj::utf8_text;

    const std::string items[] = {"apple", "りんご", "Ｃ＋＋言語", "不正\xFFバイト"};

    std::cout << "文字列\t文字数\t表示幅\n";
    for (const std::string& item : items) {
        // 表示幅に合わせて右側を空白で埋める（表示幅 12 の列）
        const std::size_t width = u::display_width(item);
        std::string padding(width < 12 ? 12 - width : 0, ' ');
        std::cout << item << padding << "\t"
                  << u::count_codepoints(item) << "\t" << width << "\n";
    }
    return 0;
}
