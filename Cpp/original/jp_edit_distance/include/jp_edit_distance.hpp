#pragma once

#include <cstddef>
#include <cstdint>
#include <limits>
#include <string_view>
#include <utility>
#include <vector>

namespace jp_edit_distance {

namespace detail {

/*
{
  "責務": { "invalid_unit_base": "不正な UTF-8 の 1 バイトを、有効なコードポイントと衝突しない単位へ写すための基準値" },
  "処理": [
    "有効なコードポイントの最大値は 0x10FFFF なので、その直後の 0x110000 を基準にする",
    "不正なバイト b は、基準値に b を足した値（0x110000 から 0x1100FF）として扱う"
  ],
  "補足": ["有効な文字と不正なバイトの単位が、互いに一致しないようにするための値"]
}
*/
inline constexpr std::uint32_t invalid_unit_base = 0x110000;

/*
{
  "責務": { "decode_next": "指定位置から UTF-8 の 1 文字（コードポイント）を取り出し、位置を次の文字へ進める" },
  "処理": [
    "ASCII はそのまま 1 バイトで返す",
    "先頭バイトから続きバイト数と最小値を決める（過剰な長さの符号化を防ぐため）",
    "続きバイトが足りない、続きバイトの形式が 10xxxxxx でない、サロゲート・上限超えの値は不正とする",
    "不正な場合は先頭の 1 バイトだけを 1 文字として進める"
  ],
  "引数": {
    "text": "取り出す UTF-8 文字列",
    "pos": "取り出しを始めるバイト位置（text.size() 未満であること）。呼び出し後は次の文字の位置に更新される"
  },
  "戻り値": { "unit": "取り出した文字の値。有効ならコードポイント、不正なら invalid_unit_base に バイトの値 を足した値" },
  "副作用": { "pos": "取り出した文字の長さ分だけ進める（1 以上）" },
  "エラー": {},
  "補足": ["例外は投げない", "pos は必ず 1 以上進むので、呼び出し側は無限ループしない"]
}
*/
inline std::uint32_t decode_next(std::string_view text, std::size_t& pos) {
    const std::size_t start = pos;
    const unsigned char lead = static_cast<unsigned char>(text[start]);

    // ASCII は 1 バイトでそのまま返す
    if (lead < 0x80) {
        pos = start + 1;
        return lead;
    }

    // 先頭バイトから、続きバイト数と最小値を決める
    std::size_t extra = 0;
    std::uint32_t cp = 0;
    std::uint32_t min_cp = 0;
    if (lead >= 0xC2 && lead <= 0xDF) {
        extra = 1;
        cp = lead & 0x1F;
        min_cp = 0x80;
    } else if (lead >= 0xE0 && lead <= 0xEF) {
        extra = 2;
        cp = lead & 0x0F;
        min_cp = 0x800;
    } else if (lead >= 0xF0 && lead <= 0xF4) {
        extra = 3;
        cp = lead & 0x07;
        min_cp = 0x10000;
    } else {
        // 続きバイトだけ、または使われない先頭バイトは不正として 1 バイトだけ進める
        pos = start + 1;
        return invalid_unit_base + lead;
    }

    // 続きバイトが足りなければ不正として 1 バイトだけ進める
    if (start + extra >= text.size()) {
        pos = start + 1;
        return invalid_unit_base + lead;
    }

    // 続きバイトを順に取り込み、形式（10xxxxxx）を確かめる
    for (std::size_t i = 1; i <= extra; ++i) {
        const unsigned char b = static_cast<unsigned char>(text[start + i]);
        if ((b & 0xC0) != 0x80) {
            pos = start + 1;
            return invalid_unit_base + lead;
        }
        cp = (cp << 6) | (b & 0x3F);
    }

    // 過剰な長さの符号化、サロゲート、Unicode の上限超えは不正とする
    if (cp < min_cp || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
        pos = start + 1;
        return invalid_unit_base + lead;
    }

    pos = start + extra + 1;
    return cp;
}

/*
{
  "責務": { "decode_units": "UTF-8 文字列を、文字（単位）の列へ変換する" },
  "処理": [
    "先頭から decode_next で 1 文字ずつ取り出し、列の末尾へ追加する",
    "入力の末尾に達したら終了する"
  ],
  "引数": {
    "text": "変換する UTF-8 文字列"
  },
  "戻り値": { "units": "文字の列。要素数は文字数（不正なバイトは 1 バイト 1 要素）" },
  "副作用": [],
  "エラー": {},
  "補足": ["メモリは入力の長さに比例する", "例外は投げない（ただし vector の確保で std::bad_alloc は起こりうる）"]
}
*/
inline std::vector<std::uint32_t> decode_units(std::string_view text) {
    std::vector<std::uint32_t> units;
    units.reserve(text.size());
    std::size_t pos = 0;
    while (pos < text.size()) {
        units.push_back(decode_next(text, pos));
    }
    return units;
}

/*
{
  "責務": { "distance_units": "2 つの文字列の編集距離を Wagner-Fischer の動的計画法で求める。途中で打ち切ることもある" },
  "処理": [
    "長さが短い方を列、長い方を行にして、メモリを短い方の長さに比例させる",
    "行列は 2 行だけ持ち、前の行から今の行を埋める",
    "各セルは 削除・挿入・置換の最小値とする（置換は同じ文字なら費用 0）",
    "行の最小値が limit を超えた時点で、以降の行の距離は必ず limit を超えるので打ち切る"
  ],
  "引数": {
    "a": "比べる 1 つ目の文字の列",
    "b": "比べる 2 つ目の文字の列",
    "limit": "打ち切りの基準となる上限値（std::size_t の最大値なら打ち切らない）"
  },
  "戻り値": { "distance": "編集距離。打ち切った場合は limit + 1 以上の値（limit を超えることだけが保証される）" },
  "副作用": [],
  "エラー": {},
  "補足": ["編集距離は a と b の順序に依存しない（対称）", "打ち切りのとき limit は std::size_t の最大値未満である"]
}
*/
inline std::size_t distance_units(const std::vector<std::uint32_t>& a,
                                  const std::vector<std::uint32_t>& b,
                                  std::size_t limit) {
    // 短い方を列（b 側）にして、2 行分のメモリで済むようにする
    const std::vector<std::uint32_t>& long_side = (b.size() <= a.size()) ? a : b;
    const std::vector<std::uint32_t>& short_side = (b.size() <= a.size()) ? b : a;
    const std::size_t n = long_side.size();
    const std::size_t m = short_side.size();

    // 1 行目は、空の行に対する距離（0, 1, 2, ...）
    std::vector<std::size_t> prev(m + 1);
    std::vector<std::size_t> cur(m + 1);
    for (std::size_t j = 0; j <= m; ++j) {
        prev[j] = j;
    }

    for (std::size_t i = 1; i <= n; ++i) {
        // 先頭列は、長い方の先頭 i 文字を全て削除する費用
        cur[0] = i;
        std::size_t row_min = cur[0];
        for (std::size_t j = 1; j <= m; ++j) {
            // 同じ文字なら置換の費用は 0、違えば 1
            const std::size_t cost = (long_side[i - 1] == short_side[j - 1]) ? 0 : 1;
            const std::size_t del = prev[j] + 1;
            const std::size_t ins = cur[j - 1] + 1;
            const std::size_t sub = prev[j - 1] + cost;
            std::size_t best = del < ins ? del : ins;
            best = best < sub ? best : sub;
            cur[j] = best;
            if (best < row_min) {
                row_min = best;
            }
        }

        // 行の最小値が limit を超えたら、最終的な距離も limit を超えるので打ち切る
        if (row_min > limit) {
            return limit + 1;
        }
        std::swap(prev, cur);
    }

    return prev[m];
}

}  // namespace detail

/*
{
  "責務": { "levenshtein": "2 つの UTF-8 文字列の編集距離（コードポイント単位の Levenshtein 距離）を返す" },
  "処理": [
    "両方の文字列を、不正なバイトを含めて文字の列へ変換する（detail::decode_units）",
    "Wagner-Fischer の動的計画法で距離を求める（2 行だけ使う）"
  ],
  "引数": {
    "a": "比べる 1 つ目の UTF-8 文字列",
    "b": "比べる 2 つ目の UTF-8 文字列"
  },
  "戻り値": { "distance": "挿入・削除・置換の最小回数（std::size_t）。同じ文字列なら 0" },
  "副作用": [],
  "エラー": {
    "不正な UTF-8": "例外は投げない。不正なバイトは 1 バイトずつ 1 文字として扱う",
    "メモリ不足": "std::bad_alloc を投げることがある（内部の vector の挙動に従う）"
  },
  "補足": [
    "文字の単位は Unicode のコードポイント（UTF-8 のバイトでは数えない）",
    "noexcept は付けない（メモリ不足を許すため）",
    "levenshtein(a, b) と levenshtein(b, a) は同じ値になる"
  ]
}
*/
inline std::size_t levenshtein(std::string_view a, std::string_view b) {
    // 上限を std::size_t の最大値にすると、途中で打ち切らない
    return detail::distance_units(detail::decode_units(a), detail::decode_units(b),
                                  std::numeric_limits<std::size_t>::max());
}

/*
{
  "責務": { "levenshtein_within": "編集距離が limit 以下なら距離を返し、超えるなら limit + 1 を返す" },
  "処理": [
    "両方の文字列を文字の列へ変換する",
    "Wagner-Fischer の動的計画法で求めるが、行の最小値が limit を超えた時点で打ち切る",
    "求めた距離が limit 以下ならその値を返し、超えるなら limit + 1 を返す"
  ],
  "引数": {
    "a": "比べる 1 つ目の UTF-8 文字列",
    "b": "比べる 2 つ目の UTF-8 文字列",
    "limit": "許容する編集距離の上限"
  },
  "戻り値": { "distance": "距離が limit 以下ならその距離、超えるなら limit + 1（std::size_t）" },
  "副作用": [],
  "エラー": {
    "不正な UTF-8": "例外は投げない。不正なバイトは 1 バイトずつ 1 文字として扱う",
    "メモリ不足": "std::bad_alloc を投げることがある（内部の vector の挙動に従う）"
  },
  "補足": [
    "limit が std::size_t の最大値のときは、levenshtein と同じ値を返す",
    "limit + 1 は limit が最大値未満のときだけ作られるので、オーバーフローしない",
    "noexcept は付けない"
  ]
}
*/
inline std::size_t levenshtein_within(std::string_view a, std::string_view b, std::size_t limit) {
    const std::size_t d = detail::distance_units(detail::decode_units(a), detail::decode_units(b), limit);
    // 打ち切りで得た値も、limit を超えていれば limit + 1 に揃える
    return d > limit ? limit + 1 : d;
}

}  // namespace jp_edit_distance
