#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace jp_bwt {

/*
{
  "責務": { "bwt_result": "前向き変換の結果（変換後の文字列と主インデックス）を 1 つにまとめて返す" },
  "フィールド": {
    "last": "巡回シフトを辞書順に並べたときの、各行の最後のバイトを並べた文字列",
    "primary": "元の文字列の巡回シフトが並んだ行の番号（0 から n - 1）"
  },
  "処理": [
    "前向き変換の結果を値として保持する"
  ],
  "副作用": {},
  "エラー": {},
  "補足": [
    "last は元の文字列と同じ大きさになる",
    "空文字列の変換では last は空、primary は 0 になる"
  ]
}
*/
struct bwt_result {
    // 変換後の文字列（各行の最後のバイト）
    std::string last;
    // 元の文字列の巡回シフトが並んだ行の番号
    std::size_t primary;
};

namespace detail {

/*
{
  "責務": { "sort_rotations": "巡回シフトを辞書順に並べ、並んだ開始位置の配列を作る" },
  "処理": [
    "各位置の順位を、そのバイトの値で初期化する",
    "長さ len の巡回部分列の順位の組で位置を並べ替え、順位を付け直す",
    "len を 2 倍にして、len が文字列の大きさ以上になるまで繰り返す（倍加法）",
    "最後に、順位と位置の組で並べ替える（同じ巡回シフトの並びは位置順）"
  ],
  "引数": {
    "text": "並べる元のバイト列（バイト単位で扱う）"
  },
  "戻り値": { "order": "巡回シフトの開始位置を辞書順に並べた配列。空文字列なら空" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "計算量は O(n log^2 n)。並べ替えには std::sort を使う",
    "len が n 以上になると順位は巡回シフトそのものを表し、等しい順位は同じ巡回シフトを意味する",
    "バイトの大小は unsigned char の値で比べる"
  ]
}
*/
inline std::vector<std::size_t> sort_rotations(std::string_view text) {
    const std::size_t n = text.size();
    // 並べ替えの対象となる開始位置（最初は 0 から n - 1 の順）
    std::vector<std::size_t> order(n);
    // 各位置の順位。最初は 1 バイトの値で決める（符号の影響を避けるため unsigned char で読む）
    std::vector<std::size_t> rank(n);
    for (std::size_t i = 0; i < n; ++i) {
        order[i] = i;
        rank[i] = static_cast<unsigned char>(text[i]);
    }
    // 順位を付け直すときの作業用の配列
    std::vector<std::size_t> next_rank(n);
    // 順位が表す巡回部分列の長さ。1 から 2 倍ずつ増やす
    std::size_t len = 1;
    while (len < n) {
        // 前半 len 文字の順位と、後半 len 文字の順位（巡回して読む）の組で比べる
        auto key_less = [&rank, n, len](std::size_t a, std::size_t b) -> bool {
            if (rank[a] != rank[b]) {
                return rank[a] < rank[b];
            }
            return rank[(a + len) % n] < rank[(b + len) % n];
        };
        std::sort(order.begin(), order.end(), key_less);
        // 並べ替えた結果で順位を付け直す。組が異なるところで順位を 1 つ増やす
        next_rank[order[0]] = 0;
        for (std::size_t j = 1; j < n; ++j) {
            next_rank[order[j]] = next_rank[order[j - 1]] + (key_less(order[j - 1], order[j]) ? 1 : 0);
        }
        rank.swap(next_rank);
        len *= 2;
    }
    // 同じ順位（同じ巡回シフト）の並びは、開始位置の小さい順にする
    std::sort(order.begin(), order.end(), [&rank](std::size_t a, std::size_t b) -> bool {
        if (rank[a] != rank[b]) {
            return rank[a] < rank[b];
        }
        return a < b;
    });
    return order;
}

}  // namespace detail

/*
{
  "責務": { "bwt_forward": "文字列を Burrows-Wheeler 変換し、変換後の文字列と主インデックスを返す" },
  "処理": [
    "巡回シフトを辞書順に並べる（detail::sort_rotations）",
    "並んだ各行の 1 つ前のバイトを順に取り、last を作る",
    "元の文字列（開始位置 0）の行番号を primary として記録する"
  ],
  "引数": {
    "text": "変換する文字列（UTF-8 のバイト列として扱う）"
  },
  "戻り値": { "result": "変換後の文字列 last と、元の文字列の行番号 primary をまとめた値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "区切り記号は付けず、同じ巡回シフトが複数ある場合は開始位置の小さい順に並べる",
    "空文字列の変換は、last が空、primary が 0 になる",
    "計算量は O(n log^2 n)"
  ]
}
*/
inline bwt_result bwt_forward(std::string_view text) {
    const std::size_t n = text.size();
    if (n == 0) {
        return bwt_result{std::string(), 0};
    }
    // 巡回シフトの並び（開始位置の配列）
    const std::vector<std::size_t> order = detail::sort_rotations(text);
    bwt_result result{std::string(n, '\0'), 0};
    for (std::size_t r = 0; r < n; ++r) {
        // 行 r の巡回シフトの開始位置
        const std::size_t start = order[r];
        // 1 つ前のバイト（開始位置 0 なら末尾のバイト）
        result.last[r] = text[(start + n - 1) % n];
        if (start == 0) {
            result.primary = r;
        }
    }
    return result;
}

/*
{
  "責務": { "bwt_inverse": "Burrows-Wheeler 変換の結果から、元の文字列を復元する" },
  "処理": [
    "last の各バイトの出現数を数え、先頭列での開始行を求める",
    "各行について、同じバイトの何番目の出現かを使って LF 対応（次に読む行）を求める",
    "primary の行から始めて LF をたどり、末尾から順にバイトを書き込む"
  ],
  "引数": {
    "last": "前向き変換で得た変換後の文字列",
    "primary": "前向き変換で得た元の文字列の行番号"
  },
  "戻り値": { "text": "復元した元の文字列" },
  "副作用": {},
  "エラー": {
    "std::out_of_range": "primary が範囲外（last が空なら 0 以外、空でなければ last の大きさ以上）"
  },
  "補足": [
    "last が正しい変換結果でない場合も、例外にはならず何らかの文字列を返す",
    "計算量は O(n) の作業用配列を使い、時間は O(n + 256)"
  ]
}
*/
inline std::string bwt_inverse(std::string_view last, std::size_t primary) {
    const std::size_t n = last.size();
    if (n == 0) {
        if (primary != 0) {
            throw std::out_of_range("jp_bwt: 空文字列の逆変換では primary は 0 でなければなりません");
        }
        return std::string();
    }
    if (primary >= n) {
        throw std::out_of_range("jp_bwt: primary が文字列の大きさ以上です");
    }
    // 各バイトの出現数
    std::array<std::size_t, 256> count{};
    for (const char ch : last) {
        ++count[static_cast<unsigned char>(ch)];
    }
    // 先頭列で、各バイトが始まる行番号（そのバイトより小さいバイトの個数）
    std::array<std::size_t, 256> first_row{};
    std::size_t sum = 0;
    for (std::size_t c = 0; c < 256; ++c) {
        first_row[c] = sum;
        sum += count[c];
    }
    // LF 対応。行 i の次に読む行は、先頭列での同じバイトの位置 + そのバイトの出現番号
    std::vector<std::size_t> lf(n);
    std::array<std::size_t, 256> seen{};
    for (std::size_t i = 0; i < n; ++i) {
        const auto c = static_cast<unsigned char>(last[i]);
        lf[i] = first_row[c] + seen[c];
        ++seen[c];
    }
    // 復元する文字列。末尾から順に埋める
    std::string text(n, '\0');
    std::size_t row = primary;
    for (std::size_t j = n; j > 0; --j) {
        text[j - 1] = last[row];
        row = lf[row];
    }
    return text;
}

/*
{
  "責務": { "前向き変換": "bwt_forward の日本語の別名" },
  "処理": [ "bwt_forward に引数を渡し、結果をそのまま返す" ],
  "引数": {
    "text": "変換する文字列（UTF-8 のバイト列として扱う）"
  },
  "戻り値": { "result": "bwt_forward と同じ変換結果（last と primary）" },
  "副作用": {},
  "エラー": {},
  "補足": ["処理の内容は bwt_forward と同じ"]
}
*/
inline bwt_result 前向き変換(std::string_view text) {
    return bwt_forward(text);
}

/*
{
  "責務": { "逆変換": "bwt_inverse の日本語の別名" },
  "処理": [ "bwt_inverse に引数を渡し、結果をそのまま返す" ],
  "引数": {
    "last": "前向き変換で得た変換後の文字列",
    "primary": "前向き変換で得た元の文字列の行番号"
  },
  "戻り値": { "text": "bwt_inverse と同じ復元した文字列" },
  "副作用": {},
  "エラー": {
    "std::out_of_range": "bwt_inverse と同じ（primary が範囲外のとき）"
  },
  "補足": ["処理の内容は bwt_inverse と同じ"]
}
*/
inline std::string 逆変換(std::string_view last, std::size_t primary) {
    return bwt_inverse(last, primary);
}

}  // namespace jp_bwt
