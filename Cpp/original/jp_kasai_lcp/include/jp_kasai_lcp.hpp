#pragma once

#include <cstddef>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_kasai_lcp {

namespace detail {

/*
{
  "責務": { "check_suffix_array": "接尾辞配列が text に対応する順列かを検査する" },
  "処理": [
    "suffix_array の大きさと text の大きさを比べる",
    "各要素が text の範囲内か確かめる",
    "同じ位置が 2 回現れないかを確かめる",
    "違反があれば std::invalid_argument を投げる"
  ],
  "引数": {
    "text": "元の UTF-8 のバイト列",
    "suffix_array": "検査する接尾辞配列"
  },
  "戻り値": [],
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "大きさが違う、範囲外の位置がある、または位置が重複している"
  },
  "補足": ["範囲外の読み取りや、inv 配列への不正な書き込みを防ぐため、Kasai 法の前に必ず呼ぶ"]
}
*/
inline void check_suffix_array(std::string_view text, const std::vector<std::size_t>& suffix_array) {
    // 接尾辞配列の大きさが文字列と違えば、以降の処理で範囲外を読むため、ここで止める
    if (suffix_array.size() != text.size()) {
        throw std::invalid_argument("jp_kasai_lcp: suffix_array の大きさが text の大きさと違います");
    }
    // 既に現れた開始位置の印（重複の検出に使う）
    std::vector<bool> seen(text.size(), false);
    for (const std::size_t pos : suffix_array) {
        // 開始位置は text の範囲内でなければならない
        if (pos >= text.size()) {
            throw std::invalid_argument("jp_kasai_lcp: suffix_array の値が text の範囲外です");
        }
        // 同じ開始位置が 2 回現れると、順列ではなく接尾辞配列として成り立たない
        if (seen[pos]) {
            throw std::invalid_argument("jp_kasai_lcp: suffix_array の値が重複しています");
        }
        seen[pos] = true;
    }
}

}  // namespace detail

/*
{
  "責務": { "kasai_lcp": "接尾辞配列から、隣り合う接尾辞の最長共通接頭辞（LCP）の配列を線形時間で作る" },
  "処理": [
    "suffix_array の大きさと各要素を検査する",
    "各接尾辞の接尾辞配列上の位置を表す逆順の配列 rank を作る",
    "文字列の位置 i を順に見て、一致長 h を前の位置の一致長から 1 つ減らして引き継ぐ",
    "接尾辞配列で 1 つ前の接尾辞と、h の位置から比べて一致長を伸ばす",
    "得た一致長を lcp[rank[i]] に入れる"
  ],
  "引数": {
    "text": "接尾辞配列の元になった UTF-8 のバイト列（バイト単位で扱う）",
    "suffix_array": "text の接尾辞配列（0 から text の大きさ - 1 までの順列）"
  },
  "戻り値": { "lcp": "lcp[i] は suffix_array[i] と suffix_array[i - 1] の一致長。lcp[0] は 0。text が空なら空" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "suffix_array の大きさが text と違う、または値が範囲外・重複している"
  },
  "補足": [
    "計算量は O(n)（Kasai, Lee, Arimura, Arikawa, Park（2001））",
    "バイトの比較は unsigned char の値で行う（std::string_view の比較規則と同じ）",
    "suffix_array が接尾辞配列として正しいかまでは確かめない。順列であることだけを確かめる"
  ]
}
*/
inline std::vector<std::size_t> kasai_lcp(std::string_view text, const std::vector<std::size_t>& suffix_array) {
    detail::check_suffix_array(text, suffix_array);
    const std::size_t n = text.size();
    // 各開始位置が接尾辞配列の何番目にあるかを表す逆順の配列
    std::vector<std::size_t> rank(n, 0);
    for (std::size_t r = 0; r < n; ++r) {
        rank[suffix_array[r]] = r;
    }
    // 結果の LCP 配列。lcp[0] は比べる相手がいないため 0 のまま
    std::vector<std::size_t> lcp(n, 0);
    // 直前の位置で得た一致長。次の位置では 1 つ減らした値から比べ始めてよい（Kasai 法の性質）
    std::size_t h = 0;
    for (std::size_t i = 0; i < n; ++i) {
        if (rank[i] == 0) {
            // 接尾辞配列の先頭は、前に並ぶ接尾辞がないので一致長は 0 にする
            h = 0;
            continue;
        }
        // 接尾辞配列で 1 つ前に並ぶ接尾辞の開始位置
        const std::size_t j = suffix_array[rank[i] - 1];
        // i と j の接尾辞を、一致しなくなるまで比べる
        while (i + h < n && j + h < n && text[i + h] == text[j + h]) {
            ++h;
        }
        lcp[rank[i]] = h;
        // 次の位置では一致長を 1 減らしてから比べ始める
        if (h > 0) {
            --h;
        }
    }
    return lcp;
}

}  // namespace jp_kasai_lcp
