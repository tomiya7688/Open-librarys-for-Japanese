#include <cstddef>
#include <cstdio>
#include <string_view>

#include "jp_edit_distance.hpp"

/*
{
  "責務": { "print_distance": "2 つの文字列の編集距離を、標準出力へ 1 行で表示する" },
  "処理": [
    "jp_edit_distance::levenshtein で距離を求める",
    "2 つの文字列と距離を 1 行に表示する"
  ],
  "引数": {
    "a": "比べる 1 つ目の UTF-8 文字列",
    "b": "比べる 2 つ目の UTF-8 文字列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "文字列の組と距離を表示する" },
  "エラー": {},
  "補足": ["表示の文字列は C 形式の %s で出すため、文字列の中に NUL 文字は含めない"]
}
*/
void print_distance(std::string_view a, std::string_view b) {
    // コードポイント単位の編集距離
    const std::size_t d = jp_edit_distance::levenshtein(a, b);
    std::printf("%.*s <-> %.*s : %zu\n",
                static_cast<int>(a.size()), a.data(),
                static_cast<int>(b.size()), b.data(), d);
}

/*
{
  "責務": { "print_within": "上限付きの距離を求め、上限以内かどうかを標準出力へ表示する" },
  "処理": [
    "jp_edit_distance::levenshtein_within で、上限以下の距離か、超えたことを示す値（limit + 1）を求める",
    "結果が limit 以下なら一致、超えていれば不一致と表示する"
  ],
  "引数": {
    "a": "比べる 1 つ目の UTF-8 文字列",
    "b": "比べる 2 つ目の UTF-8 文字列",
    "limit": "許容する編集距離の上限"
  },
  "戻り値": [],
  "副作用": { "標準出力": "上限と結果を表示する" },
  "エラー": {},
  "補足": []
}
*/
void print_within(std::string_view a, std::string_view b, std::size_t limit) {
    // 上限以下なら距離、超えていれば limit + 1
    const std::size_t d = jp_edit_distance::levenshtein_within(a, b, limit);
    std::printf("%.*s <-> %.*s (limit %zu) : %zu %s\n",
                static_cast<int>(a.size()), a.data(),
                static_cast<int>(b.size()), b.data(), limit, d,
                d <= limit ? "(within)" : "(over)");
}

/*
{
  "責務": { "main": "編集距離の使用例を標準出力へ表示する" },
  "処理": [
    "日本語の表記ゆれ（東京と東京都、ゆうびんとゆーびん）の距離を表示する",
    "上限付きの距離を、上限以内と超える場合の両方で表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "常に 0" },
  "副作用": { "標準出力": "使用例の結果を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
    print_distance("東京", "東京都");
    print_distance("ゆうびん", "ゆーびん");
    print_distance("猫", "犬");
    print_within("東京", "東京都", 1);
    print_within("東京", "大阪府", 2);
    return 0;
}
