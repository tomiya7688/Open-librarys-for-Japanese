#include <cstdio>
#include <string>

#include "kana_width.hpp"

/*
{
  "責務": { "print_codepoints": "文字列の各文字のコードポイントを、見出しと一緒に標準出力に表示する" },
  "処理": ["各文字のコードポイントを 16 進数で表示する"],
  "引数": { "label": "表示の見出し", "s": "表示する文字列" },
  "戻り値": [],
  "副作用": { "標準出力": "見出しと、各文字のコードポイントを表示する" }
}
*/
void print_codepoints(const char* label, const std::u32string& s) {
    std::printf("%s:", label);
    for (const char32_t cp : s) {
        std::printf(" U+%04X", static_cast<unsigned int>(cp));
    }
    std::printf("\n");
}

/*
{
  "責務": { "main": "半角と全角のカタカナ変換の使用例を標準出力に表示する" },
  "処理": [
    "半角カタカナを全角にする（濁点・半濁点は結合する）",
    "全角カタカナを半角にする（濁音・半濁音は 2 文字に分ける）",
    "長音と中点が残ることを示す"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "変換の結果を表示する" }
}
*/
int main() {
    namespace kw = kana_width;

    // 半角→全角: 濁点を結合して 1 文字にする
    const std::u32string half = U"ｶﾞｯｺｰ ﾊﾟｰﾃｨｰ";
    print_codepoints("半角", half);
    print_codepoints("全角にした結果", kw::to_fullwidth_kana(half));

    // 全角→半角: 濁音・半濁音は 2 文字に分ける
    const std::u32string full = U"ガッコー・パーティー";
    print_codepoints("全角", full);
    print_codepoints("半角にした結果", kw::to_halfwidth_kana(full));
    return 0;
}
