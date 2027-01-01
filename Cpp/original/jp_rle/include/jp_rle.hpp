#pragma once

#include <cstddef>
#include <limits>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_rle {

/*
{
  "責務": { "run": "同じ値が続く区間を、（値, 長さ）の組で表す型" },
  "処理": [
    "値の型 T と、長さを表す std::size_t の std::pair として定める"
  ],
  "引数": {
    "T": "等値比較（==）できる値の型"
  },
  "戻り値": {},
  "副作用": {},
  "例外": {},
  "補足": [
    "first が値、second が長さ（std::size_t）"
  ]
}
*/
template <typename T>
using run = std::pair<T, std::size_t>;

/*
{
  "責務": { "rle_encode": "入力の列を、同じ値の連続ごとの（値, 長さ）の列にする" },
  "処理": [
    "入力を先頭から順に読む",
    "直前の run と同じ値なら、その run の長さを 1 増やす",
    "違う値なら、長さ 1 の新しい run を末尾に追加する"
  ],
  "引数": {
    "data": "符号化する元の列"
  },
  "戻り値": { "runs": "同じ値の連続を 1 つにまとめた（値, 長さ）の列。空の入力なら空の列" },
  "副作用": {},
  "例外": {},
  "補足": [
    "結果の隣り合う run の値は必ず異なる",
    "長さの合計は data の大きさと一致する"
  ]
}
*/
template <typename T>
std::vector<run<T>> rle_encode(const std::vector<T>& data) {
    // 符号化の結果（（値, 長さ）の列）
    std::vector<run<T>> runs;
    for (const T& value : data) {
        // 直前の run と同じ値なら連続として長さを増やす
        if (!runs.empty() && runs.back().first == value) {
            ++runs.back().second;
        } else {
            // 値が変わったので新しい run を作る
            runs.emplace_back(value, std::size_t{1});
        }
    }
    return runs;
}

/*
{
  "責務": { "rle_decode": "（値, 長さ）の列を、元の列に戻す" },
  "処理": [
    "全ての run の長さを先に検査し、長さ 0 があれば例外にする",
    "長さの合計が std::size_t の上限を超えないか先に検査する",
    "合計長の領域を確保し、各 run の値を長さの回数だけ追加する"
  ],
  "引数": {
    "runs": "（値, 長さ）の列。長さは 1 以上であること"
  },
  "戻り値": { "data": "復号した元の列。空の列なら空の列" },
  "副作用": { "メモリ": "戻り値の列の領域を確保する" },
  "例外": {
    "std::invalid_argument": "長さが 0 の run がある場合",
    "std::length_error": "長さの合計が std::size_t の上限を超える場合"
  },
  "補足": [
    "検査を確保より先に行うため、不正な入力では大きな領域を確保しない"
  ]
}
*/
template <typename T>
std::vector<T> rle_decode(const std::vector<run<T>>& runs) {
    // 長さの合計（上限を超えないように検査しながら加算する）
    std::size_t total = 0;
    for (const run<T>& r : runs) {
        if (r.second == 0) {
            throw std::invalid_argument("jp_rle: 長さ 0 の run は使えません");
        }
        // total + r.second が上限を超えるかを、オーバーフローを起こさずに判定する
        if (r.second > std::numeric_limits<std::size_t>::max() - total) {
            throw std::length_error("jp_rle: 復号の合計長が std::size_t の上限を超えます");
        }
        total += r.second;
    }

    std::vector<T> data;
    data.reserve(total);
    for (const run<T>& r : runs) {
        // 同じ値を長さの回数だけ追加する
        for (std::size_t i = 0; i < r.second; ++i) {
            data.push_back(r.first);
        }
    }
    return data;
}

/*
{
  "責務": { "ランレングス符号化": "rle_encode の日本語の別名" },
  "処理": [
    "rle_encode へそのまま委譲する"
  ],
  "引数": {
    "data": "符号化する元の列"
  },
  "戻り値": { "runs": "rle_encode と同じ（値, 長さ）の列" },
  "副作用": {},
  "例外": {},
  "補足": ["同じ結果になることをテストで確かめる"]
}
*/
template <typename T>
inline std::vector<run<T>> ランレングス符号化(const std::vector<T>& data) {
    return rle_encode(data);
}

/*
{
  "責務": { "ランレングス復号": "rle_decode の日本語の別名" },
  "処理": [
    "rle_decode へそのまま委譲する"
  ],
  "引数": {
    "runs": "（値, 長さ）の列"
  },
  "戻り値": { "data": "rle_decode と同じ復号した列" },
  "副作用": { "メモリ": "戻り値の列の領域を確保する" },
  "例外": {
    "std::invalid_argument": "長さが 0 の run がある場合",
    "std::length_error": "長さの合計が std::size_t の上限を超える場合"
  },
  "補足": ["例外の種類は rle_decode と同じ"]
}
*/
template <typename T>
inline std::vector<T> ランレングス復号(const std::vector<run<T>>& runs) {
    return rle_decode(runs);
}

}  // namespace jp_rle
