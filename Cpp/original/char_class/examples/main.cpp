#include <cstdio>

#include "char_class.hpp"

/*
{
  "責務": { "class_name": "文字の種類を、表示用の英語の名前に変換する" },
  "処理": ["列挙型の値を照合して名前を返す"],
  "引数": { "c": "文字の種類" },
  "戻り値": { "name": "種類の名前（例: Hiragana）" }
}
*/
const char* class_name(char_class::CharClass c) {
    switch (c) {
        case char_class::CharClass::Hiragana:          return "Hiragana";
        case char_class::CharClass::Katakana:          return "Katakana";
        case char_class::CharClass::Kanji:             return "Kanji";
        case char_class::CharClass::FullwidthAscii:    return "FullwidthAscii";
        case char_class::CharClass::HalfwidthKatakana: return "HalfwidthKatakana";
        case char_class::CharClass::Ascii:             return "Ascii";
        case char_class::CharClass::Other:             return "Other";
    }
    return "Other";
}

/*
{
  "責務": { "main": "いくつかの文字の種類を判定し、標準出力に表示する使用例" },
  "処理": [
    "文字と、その文字のコードポイントを並べる",
    "classify で種類を求めて名前と一緒に表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "文字ごとの種類を表示する" }
}
*/
int main() {
    // 判定する文字（コードポイント）の一覧
    const char32_t samples[] = {U'a', U'あ', U'ア', U'ー', U'日', U'Ａ', U'ｱ', U'!'};

    std::printf("コードポイント\t種類\n");
    for (const char32_t cp : samples) {
        std::printf("U+%04X\t%s\n", static_cast<unsigned int>(cp),
                    class_name(char_class::classify(cp)));
    }
    return 0;
}
