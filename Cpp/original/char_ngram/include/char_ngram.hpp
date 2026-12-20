#pragma once

#include <cstddef>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace char_ngram {

/*
{
  "責務": { "count": "長さ length の文字列から取れる n-gram の件数を求める" },
  "処理": [
    "n が 0 なら std::invalid_argument を投げる",
    "length が n より小さければ 0 を返す",
    "length - n に 1 を足した値を返す（加算の前に減算で判定するため溢れない）"
  ],
  "引数": {
    "length": "文字列の長さ（char32_t の個数）",
    "n": "n-gram の長さ（1 以上）"
  },
  "戻り値": { "件数": "length >= n なら length - n + 1、それ以外は 0" },
  "エラー": { "std::invalid_argument": "n が 0 のとき" },
  "補足": ["切り上げは使わない。件数は整数の減算だけで求める"]
}
*/
inline std::size_t count(std::size_t length, std::size_t n) {
    // n が 0 だと部分文字列の長さが決まらないので例外にする
    if (n == 0) {
        throw std::invalid_argument("char_ngram::count: n must be greater than 0");
    }
    // 文字列が n より短ければ取れる n-gram は無い
    if (length < n) {
        return 0;
    }
    // length - n は 0 以上なので、1 を足しても溢れない
    return length - n + 1;
}

/*
{
  "責務": { "ngrams": "文字列から先頭順に n 文字ずつの部分文字列を取り出す" },
  "処理": [
    "n が 0 なら std::invalid_argument を投げる",
    "text の長さが n より短ければ空のリストを返す",
    "件数を count で求め、領域を確保する",
    "位置 0 から位置 length - n まで 1 文字ずつずらし、n 文字の部分文字列を追加する"
  ],
  "引数": {
    "text": "対象の文字列（UTF-32 の char32_t 単位で数える）",
    "n": "1 つの n-gram の文字数（1 以上）"
  },
  "戻り値": { "grams": "先頭から順に並んだ n-gram のリスト。取れなければ空" },
  "エラー": { "std::invalid_argument": "n が 0 のとき" },
  "補足": [
    "数えるのはコードポイント単位。結合文字（濁点の結合形など）は別の 1 文字として扱う",
    "絵文字のようにコードポイントが 1 つの文字は 1 文字として数える"
  ]
}
*/
inline std::vector<std::u32string> ngrams(std::u32string_view text, std::size_t n) {
    // n が 0 の検査は count に任せ、件数を先に求める
    const std::size_t total = count(text.size(), n);
    std::vector<std::u32string> grams;
    // 取れない時は空のまま返す
    if (total == 0) {
        return grams;
    }
    grams.reserve(total);
    // 先頭から 1 文字ずつずらして n 文字を切り出す
    for (std::size_t pos = 0; pos < total; ++pos) {
        grams.emplace_back(text.substr(pos, n));
    }
    return grams;
}

}  // namespace char_ngram
