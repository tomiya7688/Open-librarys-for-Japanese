#ifndef OLJ_JP_LCS_HPP
#define OLJ_JP_LCS_HPP

#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace jp_lcs {

namespace detail {

/*
{
  "責務": { "decode_utf8": "UTF-8 の文字列を Unicode コードポイントの列へ変換する" },
  "処理": [
    "先頭バイトから、続くバイト数を決める",
    "続きのバイトが 10xxxxxx の形かを確かめる",
    "過長形式・サロゲート・U+10FFFF 超えを不正として拒否する",
    "コードポイントを順に配列へ入れる"
  ],
  "引数": { "text": "UTF-8 の入力文字列" },
  "戻り値": { "codepoints": "コードポイントの列。空入力なら空の列" },
  "エラー": { "std::invalid_argument": "不正な UTF-8 が含まれる" },
  "補足": [
    "BOM は特別扱いせず、そのまま U+FEFF として扱う",
    "NUL 文字 (U+0000) も通常の文字として扱う"
  ]
}
*/
inline std::vector<char32_t> decode_utf8(std::string_view text) {
    // 結果のコードポイント列
    std::vector<char32_t> out;
    // 現在の読み取り位置（バイト単位）
    std::size_t pos = 0;
    while (pos < text.size()) {
        // 先頭バイト
        const auto lead = static_cast<unsigned char>(text[pos]);
        // 続くバイト数と、その形式で許される最小のコードポイント
        std::size_t extra = 0;
        char32_t cp = 0;
        char32_t min_cp = 0;
        if (lead < 0x80U) {
            // ASCII 1 バイト
            out.push_back(static_cast<char32_t>(lead));
            ++pos;
            continue;
        } else if ((lead & 0xE0U) == 0xC0U) {
            extra = 1;
            cp = static_cast<char32_t>(lead & 0x1FU);
            min_cp = 0x80;
        } else if ((lead & 0xF0U) == 0xE0U) {
            extra = 2;
            cp = static_cast<char32_t>(lead & 0x0FU);
            min_cp = 0x800;
        } else if ((lead & 0xF8U) == 0xF0U) {
            extra = 3;
            cp = static_cast<char32_t>(lead & 0x07U);
            min_cp = 0x10000;
        } else {
            // 継続バイトの単独出現、または 0xF8 以上は不正
            throw std::invalid_argument("jp_lcs: 不正な UTF-8（先頭バイト）");
        }
        // 続きのバイトが足りなければ途中で終わっている
        if (pos + extra >= text.size()) {
            throw std::invalid_argument("jp_lcs: 不正な UTF-8（途中で終わっている）");
        }
        for (std::size_t k = 1; k <= extra; ++k) {
            // 続きのバイト
            const auto cont = static_cast<unsigned char>(text[pos + k]);
            if ((cont & 0xC0U) != 0x80U) {
                throw std::invalid_argument("jp_lcs: 不正な UTF-8（続きのバイト）");
            }
            cp = static_cast<char32_t>((cp << 6U) | static_cast<char32_t>(cont & 0x3FU));
        }
        if (cp < min_cp) {
            // 過長形式は同じ値の別表現になるため拒否する
            throw std::invalid_argument("jp_lcs: 不正な UTF-8（過長形式）");
        }
        if (cp >= 0xD800U && cp <= 0xDFFFU) {
            throw std::invalid_argument("jp_lcs: 不正な UTF-8（サロゲート）");
        }
        if (cp > 0x10FFFFU) {
            throw std::invalid_argument("jp_lcs: 不正な UTF-8（範囲外）");
        }
        out.push_back(cp);
        pos += extra + 1;
    }
    return out;
}

/*
{
  "責務": { "checked_table_size": "行数と列数から表の要素数を求め、溢れていれば例外にする" },
  "処理": [
    "行数と列数の積が size_t に収まるかを確かめる",
    "収まる場合は積を返す"
  ],
  "引数": {
    "rows": "表の行数",
    "cols": "表の列数"
  },
  "戻り値": { "size": "表の要素数" },
  "エラー": { "std::length_error": "要素数が size_t に収まらない" },
  "補足": ["bad_alloc は標準ライブラリが投げるものをそのまま通す"]
}
*/
inline std::size_t checked_table_size(std::size_t rows, std::size_t cols) {
    // 0 でない場合の除算による溢れ判定
    if (cols != 0 && rows > std::numeric_limits<std::size_t>::max() / cols) {
        throw std::length_error("jp_lcs: 表が大きすぎます");
    }
    return rows * cols;
}

}  // namespace detail

/*
{
  "責務": { "lcs_length": "2 つの UTF-8 文字列の最長共通部分列 (LCS) の長さを返す" },
  "処理": [
    "両方の入力を UTF-8 として検査し、コードポイント列へ変換する",
    "短い方を列側にして、表の 2 行だけを使う動的計画法で長さを求める"
  ],
  "引数": {
    "a": "1 つ目の UTF-8 文字列",
    "b": "2 つ目の UTF-8 文字列"
  },
  "戻り値": { "length": "LCS の長さ（コードポイント数）" },
  "副作用": { "メモリ": "コードポイント列と 2 行分の一時配列を確保する" },
  "エラー": {
    "std::invalid_argument": "a か b が不正な UTF-8",
    "std::length_error": "表が大きすぎる（実際には起きにくい）"
  },
  "補足": [
    "空の入力を含む場合は 0 を返す",
    "比較の単位はコードポイントで、結合文字やグラフェムは区別しない"
  ]
}
*/
inline std::size_t lcs_length(std::string_view a, std::string_view b) {
    // 変換後のコードポイント列
    const std::vector<char32_t> x = detail::decode_utf8(a);
    const std::vector<char32_t> y0 = detail::decode_utf8(b);
    // 列側を短くして、一時配列を小さくする
    const std::vector<char32_t>& row_src = x.size() < y0.size() ? y0 : x;
    const std::vector<char32_t>& col_src = x.size() < y0.size() ? x : y0;
    // 列数（短い方の長さ）
    const std::size_t cols = col_src.size();
    if (cols == 0) {
        return 0;
    }
    // 1 行前の値と現在行の値（添字は 0..cols）
    std::vector<std::size_t> prev(cols + 1, 0);
    std::vector<std::size_t> curr(cols + 1, 0);
    for (const char32_t r : row_src) {
        // 先頭列は常に 0
        curr[0] = 0;
        for (std::size_t j = 1; j <= cols; ++j) {
            if (r == col_src[j - 1]) {
                // 文字が一致すれば、左上の値に 1 を足す
                curr[j] = prev[j - 1] + 1;
            } else {
                // 一致しなければ、上と左の大きい方を採る
                curr[j] = prev[j] > curr[j - 1] ? prev[j] : curr[j - 1];
            }
        }
        // 次の行のために入れ替える
        prev.swap(curr);
    }
    return prev[cols];
}

/*
{
  "責務": { "lcs": "2 つの UTF-8 文字列の最長共通部分列 (LCS) を 1 つ求めて UTF-32 で返す" },
  "処理": [
    "両方の入力を UTF-8 として検査し、コードポイント列へ変換する",
    "接尾辞ごとの LCS 長の全表を作る",
    "先頭から、一致して最適な文字を優先して取り出す",
    "一致しない場合は、b 側を捨てても最適が保たれるなら b 側を進め、そうでなければ a 側を進める"
  ],
  "引数": {
    "a": "1 つ目の UTF-8 文字列",
    "b": "2 つ目の UTF-8 文字列"
  },
  "戻り値": { "subsequence": "LCS の 1 つ（コードポイントの列を std::u32string で返す）" },
  "副作用": { "メモリ": "(n+1)×(m+1) の全表と、コードポイント列を確保する" },
  "エラー": {
    "std::invalid_argument": "a か b が不正な UTF-8",
    "std::length_error": "全表が大きすぎる"
  },
  "補足": [
    "同じ長さの LCS が複数あるときは、a 側で先頭に近い一致を優先した 1 つを返す（例: ab と ba なら a）",
    "空の入力を含む場合は空文字列を返す",
    "全表を持つため、メモリは入力長の積に比例する。長い入力には lcs_length を使う"
  ]
}
*/
inline std::u32string lcs(std::string_view a, std::string_view b) {
    // 変換後のコードポイント列
    const std::vector<char32_t> x = detail::decode_utf8(a);
    const std::vector<char32_t> y = detail::decode_utf8(b);
    // 行数 n+1、列数 m+1 の全表
    const std::size_t n = x.size();
    const std::size_t m = y.size();
    const std::size_t cols = m + 1;
    const std::size_t total = detail::checked_table_size(n + 1, cols);
    // S[i][j] は x[i..] と y[j..] の LCS 長。添字は flat に並べる
    std::vector<std::size_t> table(total, 0);
    // (i, j) の要素の位置を返す
    auto at = [cols](std::size_t i, std::size_t j) { return i * cols + j; };
    for (std::size_t i = n; i-- > 0;) {
        for (std::size_t j = m; j-- > 0;) {
            if (x[i] == y[j]) {
                // 一致すれば、右下に 1 を足す
                table[at(i, j)] = table[at(i + 1, j + 1)] + 1;
            } else {
                // 一致しなければ、下と右の大きい方を採る
                const std::size_t down = table[at(i + 1, j)];
                const std::size_t right = table[at(i, j + 1)];
                table[at(i, j)] = down > right ? down : right;
            }
        }
    }
    // 復元結果
    std::u32string result;
    result.reserve(table[at(0, 0)]);
    // 現在位置
    std::size_t i = 0;
    std::size_t j = 0;
    while (i < n && j < m) {
        const std::size_t here = table[at(i, j)];
        if (x[i] == y[j] && here == table[at(i + 1, j + 1)] + 1) {
            // 一致して最適なら、その文字を採用して両方進める
            result.push_back(static_cast<char32_t>(x[i]));
            ++i;
            ++j;
        } else if (table[at(i, j + 1)] == here) {
            // b 側の文字を捨てても最適が保てるなら、b 側を進める（a 側の先頭寄りの一致を残す）
            ++j;
        } else {
            // それ以外は a 側を進める（この場合は a 側を捨てても最適が保たれる）
            ++i;
        }
    }
    return result;
}

}  // namespace jp_lcs

#endif  // OLJ_JP_LCS_HPP
