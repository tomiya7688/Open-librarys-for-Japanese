#include <cstdio>

#include "kana_gojuon.hpp"

/*
{
  "責務": { "row_name": "行の列挙値を表示用の名前に変換する" },
  "処理": [
    "Row の値に対応する名前を返す",
    "対象外の Row::None は「なし」を返す"
  ],
  "引数": {
    "row": "変換する行"
  },
  "戻り値": { "name": "行の名前（ASCII の文字列）" },
  "エラー": {},
  "補足": ["表示用なので、戻り値は静的な文字列を指す"]
}
*/
const char* row_name(kana_gojuon::Row row) {
    switch (row) {
        case kana_gojuon::Row::A:
            return "A";
        case kana_gojuon::Row::Ka:
            return "Ka";
        case kana_gojuon::Row::Sa:
            return "Sa";
        case kana_gojuon::Row::Ta:
            return "Ta";
        case kana_gojuon::Row::Na:
            return "Na";
        case kana_gojuon::Row::Ha:
            return "Ha";
        case kana_gojuon::Row::Ma:
            return "Ma";
        case kana_gojuon::Row::Ya:
            return "Ya";
        case kana_gojuon::Row::Ra:
            return "Ra";
        case kana_gojuon::Row::Wa:
            return "Wa";
        case kana_gojuon::Row::None:
            break;
    }
    return "None";
}

/*
{
  "責務": { "dan_name": "段の列挙値を表示用の名前に変換する" },
  "処理": [
    "Dan の値に対応する名前を返す",
    "対象外の Dan::None は「なし」を返す"
  ],
  "引数": {
    "dan": "変換する段"
  },
  "戻り値": { "name": "段の名前（ASCII の文字列）" },
  "エラー": {},
  "補足": ["表示用なので、戻り値は静的な文字列を指す"]
}
*/
const char* dan_name(kana_gojuon::Dan dan) {
    switch (dan) {
        case kana_gojuon::Dan::A:
            return "A";
        case kana_gojuon::Dan::I:
            return "I";
        case kana_gojuon::Dan::U:
            return "U";
        case kana_gojuon::Dan::E:
            return "E";
        case kana_gojuon::Dan::O:
            return "O";
        case kana_gojuon::Dan::None:
            break;
    }
    return "None";
}

/*
{
  "責務": { "print_cell": "文字の行と段を標準出力に表示する" },
  "処理": [
    "row_of と dan_of で行と段を求める",
    "文字のコードポイント・行・段を 1 行に表示する"
  ],
  "引数": {
    "c": "表示する文字"
  },
  "戻り値": [],
  "副作用": { "標準出力": "文字の行と段を 1 行で表示する" },
  "エラー": {}
}
*/
void print_cell(char32_t c) {
    std::printf("U+%04lX: row=%s dan=%s gojuon=%s\n", static_cast<unsigned long>(c),
                row_name(kana_gojuon::row_of(c)), dan_name(kana_gojuon::dan_of(c)),
                kana_gojuon::is_gojuon(c) ? "yes" : "no");
}

/*
{
  "責務": { "main": "ライブラリの使用例を標準出力に表示する" },
  "処理": [
    "清音・小書き・濁音・ゐ/ゑ・対象外の文字を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す" },
  "副作用": { "標準出力": "使用例の結果を表示する" },
  "エラー": {},
  "補足": ["字の並びは表示の例であり、判定の規則は README を参照する"]
}
*/
int main() {
    print_cell(U'か');   // 清音
    print_cell(U'ぱ');   // 半濁音は Ha 行 A 段
    print_cell(U'ゃ');   // 小書きは Ya 行 A 段
    print_cell(U'ゐ');   // Wa 行 I 段
    print_cell(U'ヴ');   // 行なし
    print_cell(U'ん');   // 行なし
    print_cell(U'漢');   // 行なし
    return 0;
}
