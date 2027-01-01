#pragma once

#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_count_min {

/*
{
  "責務": { "CountMin": "Count-Min Sketch の状態。深さ（行数）× 幅（列数）の計数表を持つ" },
  "フィールド": {
    "width": "1 行あたりの列数（1 以上）",
    "depth": "行数。行ごとに別のハッシュ関数を使う（1 以上）",
    "counters": "depth × width の計数表。行優先で並べ、行 r の列 c は counters[r * width + c]"
  },
  "処理": [
    "count_min_new で幅と深さを決め、計数表を 0 で初期化する",
    "count_min_add で要素ごとに各行の列を求め、その計数を加算する",
    "count_min_estimate で各行の計数の最小値を返す"
  ],
  "補足": [
    "フィールドを直接書き換えると不変条件が崩れるため、通常は関数経由で使う",
    "counters の大きさが width × depth と一致しない場合、関数は std::invalid_argument を投げる"
  ]
}
*/
struct CountMin {
    std::size_t width;
    std::size_t depth;
    std::vector<std::uint64_t> counters;
};

namespace detail {

/*
{
  "責務": { "mix64": "64 ビットの値を混ぜて散らす（SplitMix64 の仕上げ部分）" },
  "処理": [
    "上位と下位の bit を混ぜ、乗算で散らす",
    "同じ操作を 2 回行い、混ぜた値を返す"
  ],
  "引数": { "x": "混ぜる 64 ビットの値" },
  "戻り値": { "mixed": "混ぜた後の 64 ビットの値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "行ごとの乗数と加算値を作るために使う",
    "同じ入力には常に同じ値を返す"
  ]
}
*/
inline std::uint64_t mix64(std::uint64_t x) {
    x ^= x >> 30;
    x *= 0xBF58476D1CE4E5B9ULL;
    x ^= x >> 27;
    x *= 0x94D049BB133111EBULL;
    x ^= x >> 31;
    return x;
}

/*
{
  "責務": { "base_hash": "要素のバイト列から 64 ビットの基礎ハッシュを作る（FNV-1a）" },
  "処理": [
    "FNV-1a の初期値から始める",
    "各バイトを XOR してから FNV の素数を乗じる",
    "最後の値を返す"
  ],
  "引数": { "item": "ハッシュする要素のバイト列" },
  "戻り値": { "hash": "64 ビットの基礎ハッシュ" },
  "副作用": {},
  "エラー": {},
  "補足": ["各行のハッシュは、この値に行ごとの乗算系ハッシュを掛けて作る"]
}
*/
inline std::uint64_t base_hash(std::string_view item) {
    // FNV-1a の 64 ビット初期値
    std::uint64_t h = 14695981039346656037ULL;
    for (unsigned char c : item) {
        h ^= c;
        h *= 1099511628211ULL;
    }
    return h;
}

/*
{
  "責務": { "row_index": "要素が行 row でどの列に入るかを求める" },
  "処理": [
    "行番号から、その行専用の奇数の乗数と加算値を作る",
    "基礎ハッシュに加算値を足し、乗数を掛ける",
    "上位の bit を下位へ混ぜ、幅で割った余りを列番号とする"
  ],
  "引数": {
    "base": "base_hash で求めた基礎ハッシュ",
    "row": "行番号（0 から depth - 1）",
    "width": "列数（1 以上）"
  },
  "戻り値": { "column": "0 から width - 1 の列番号" },
  "副作用": {},
  "エラー": {},
  "補足": ["乗数は奇数にして、乗算で bit が消えないようにする"]
}
*/
inline std::size_t row_index(std::uint64_t base, std::size_t row, std::size_t width) {
    // 行ごとの乗数（奇数）と加算値。行番号から決まるので、同じ行は常に同じ関数になる
    const std::uint64_t mult = mix64(static_cast<std::uint64_t>(row) + 1) | 1ULL;
    const std::uint64_t add = mix64(static_cast<std::uint64_t>(row) + 0x9E3779B97F4A7C15ULL);
    std::uint64_t h = (base + add) * mult;
    h ^= h >> 32;
    return static_cast<std::size_t>(h % width);
}

/*
{
  "責務": { "check_shape": "スケッチの幅・深さ・計数表の大きさが整合しているかを確かめる" },
  "処理": [
    "幅と深さが 1 以上か確かめる",
    "計数表の大きさが幅と深さの積と一致するか確かめる",
    "不整合なら std::invalid_argument を投げる"
  ],
  "引数": { "sketch": "確かめる Count-Min Sketch" },
  "戻り値": {},
  "副作用": {},
  "エラー": { "std::invalid_argument": "幅か深さが 0、または計数表の大きさが合わない" },
  "補足": ["count_min_add と count_min_estimate の先頭で呼ぶ"]
}
*/
inline void check_shape(const CountMin& sketch) {
    if (sketch.width == 0 || sketch.depth == 0) {
        throw std::invalid_argument("jp_count_min: 幅と深さは 1 以上が必要です");
    }
    if (sketch.counters.size() != sketch.width * sketch.depth) {
        throw std::invalid_argument("jp_count_min: 計数表の大きさが幅と深さの積と一致しません");
    }
}

}  // namespace detail

/*
{
  "責務": { "count_min_new": "幅と深さから、全て 0 の空の Count-Min Sketch を作る" },
  "処理": [
    "幅か深さが 0 なら std::invalid_argument を投げる",
    "幅と深さの積が size_t を超えるなら std::invalid_argument を投げる",
    "幅 × 深さの大きさの計数表を 0 で作る"
  ],
  "引数": {
    "width": "1 行あたりの列数（1 以上）",
    "depth": "行数（1 以上）"
  },
  "戻り値": { "sketch": "空の Count-Min Sketch" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "幅または深さが 0、または積が大きすぎる" },
  "補足": [
    "メモリ使用量は幅 × 深さ × 8 バイト程度で、登録する要素数には依存しない",
    "幅を大きくすると過大評価が減り、深さを大きくすると誤差の外れが減る"
  ]
}
*/
inline CountMin count_min_new(std::size_t width, std::size_t depth) {
    if (width == 0 || depth == 0) {
        throw std::invalid_argument("jp_count_min: 幅と深さは 1 以上が必要です");
    }
    if (width > std::numeric_limits<std::size_t>::max() / depth) {
        throw std::invalid_argument("jp_count_min: 幅と深さの積が大きすぎます");
    }
    return CountMin{width, depth, std::vector<std::uint64_t>(width * depth, 0)};
}

/*
{
  "責務": { "count_min_add": "要素を指定回数だけ、全ての行の対応する列へ加算する" },
  "処理": [
    "形が正しいか確かめ、count が 0 なら何もせず戻る",
    "要素の基礎ハッシュを求め、各行の列番号を求める",
    "どの行でも加算後の値が uint64_t を超えないか先に確かめる",
    "全ての行で計数を加算する"
  ],
  "引数": {
    "sketch": "加算先の Count-Min Sketch",
    "item": "数える要素のバイト列",
    "count": "加算する回数（既定値は 1）"
  },
  "戻り値": {},
  "副作用": { "sketch.counters": "対応する各行の計数を count だけ増やす" },
  "エラー": {
    "std::invalid_argument": "sketch の幅・深さ・計数表の大きさが不正",
    "std::overflow_error": "加算すると計数が uint64_t の上限を超える（その場合は何も変更しない）"
  },
  "補足": [
    "失敗時に一部の行だけ加算されることはない（先に全行を確かめてから加算する）",
    "count に 0 を渡すと何も変わらない"
  ]
}
*/
inline void count_min_add(CountMin& sketch, std::string_view item, std::uint64_t count = 1) {
    detail::check_shape(sketch);
    if (count == 0) {
        return;
    }
    const std::uint64_t base = detail::base_hash(item);
    // 各行で加算する位置（counters の添字）を先に求める
    std::vector<std::size_t> positions;
    positions.reserve(sketch.depth);
    for (std::size_t row = 0; row < sketch.depth; ++row) {
        positions.push_back(row * sketch.width + detail::row_index(base, row, sketch.width));
    }
    // 加算がどれも溢れないことを先に確かめ、溢れる時は何も変えない
    for (std::size_t pos : positions) {
        if (sketch.counters[pos] > std::numeric_limits<std::uint64_t>::max() - count) {
            throw std::overflow_error("jp_count_min: 計数が uint64_t の上限を超えます");
        }
    }
    for (std::size_t pos : positions) {
        sketch.counters[pos] += count;
    }
}

/*
{
  "責務": { "count_min_estimate": "要素の出現回数の推定値を返す。真の回数以上になる" },
  "処理": [
    "形が正しいか確かめる",
    "要素の基礎ハッシュを求め、各行の対応する計数を読む",
    "読んだ計数の最小値を返す"
  ],
  "引数": {
    "sketch": "検索する Count-Min Sketch",
    "item": "出現回数を知りたい要素のバイト列"
  },
  "戻り値": { "estimate": "推定の出現回数（真の回数以上）" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "sketch の幅・深さ・計数表の大きさが不正" },
  "補足": [
    "一度も加算していない要素でも、ハッシュの衝突があると 0 より大きい値を返す",
    "計数が溢れない範囲では、推定は真の回数以上になる"
  ]
}
*/
inline std::uint64_t count_min_estimate(const CountMin& sketch, std::string_view item) {
    detail::check_shape(sketch);
    const std::uint64_t base = detail::base_hash(item);
    // 各行の計数の最小値。初期値は最大値にして、最初の行で必ず更新されるようにする
    std::uint64_t best = std::numeric_limits<std::uint64_t>::max();
    for (std::size_t row = 0; row < sketch.depth; ++row) {
        const std::size_t pos = row * sketch.width + detail::row_index(base, row, sketch.width);
        if (sketch.counters[pos] < best) {
            best = sketch.counters[pos];
        }
    }
    return best;
}

/*
{
  "責務": { "カウントミン_作成": "count_min_new の日本語の別名" },
  "処理": ["count_min_new にそのまま委譲する"],
  "引数": {
    "width": "1 行あたりの列数（1 以上）",
    "depth": "行数（1 以上）"
  },
  "戻り値": { "sketch": "空の Count-Min Sketch" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "幅または深さが 0、または積が大きすぎる" },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline CountMin カウントミン_作成(std::size_t width, std::size_t depth) {
    return count_min_new(width, depth);
}

/*
{
  "責務": { "カウントミン_加算": "count_min_add の日本語の別名" },
  "処理": ["count_min_add にそのまま委譲する"],
  "引数": {
    "sketch": "加算先の Count-Min Sketch",
    "item": "数える要素のバイト列",
    "count": "加算する回数（既定値は 1）"
  },
  "戻り値": {},
  "副作用": { "sketch.counters": "対応する各行の計数を count だけ増やす" },
  "エラー": {
    "std::invalid_argument": "sketch の形が不正",
    "std::overflow_error": "計数が uint64_t の上限を超える"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline void カウントミン_加算(CountMin& sketch, std::string_view item, std::uint64_t count = 1) {
    count_min_add(sketch, item, count);
}

/*
{
  "責務": { "カウントミン_推定": "count_min_estimate の日本語の別名" },
  "処理": ["count_min_estimate にそのまま委譲する"],
  "引数": {
    "sketch": "検索する Count-Min Sketch",
    "item": "出現回数を知りたい要素のバイト列"
  },
  "戻り値": { "estimate": "推定の出現回数（真の回数以上）" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "sketch の形が不正" },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::uint64_t カウントミン_推定(const CountMin& sketch, std::string_view item) {
    return count_min_estimate(sketch, item);
}

}  // namespace jp_count_min
