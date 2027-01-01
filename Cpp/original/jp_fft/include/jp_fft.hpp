#pragma once

#include <cmath>
#include <complex>
#include <cstddef>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_fft {

/*
{
  "責務": { "Complex": "FFT で扱う複素数の型（std::complex<double> の別名）" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "実数の列は虚部を 0 にした複素数の列として渡す"
  ]
}
*/
using Complex = std::complex<double>;

namespace detail {

/*
{
  "責務": { "is_power_of_two": "長さが 1 以上の 2 の冪かどうかを判定する" },
  "処理": [
    "0 なら偽を返す",
    "n と n-1 のビット積が 0 なら 2 の冪とみなす"
  ],
  "引数": {
    "n": "判定する長さ"
  },
  "戻り値": {
    "ok": "2 の冪なら真、それ以外は偽"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "n = 1（2 の 0 乗）は真とする"
  ]
}
*/
inline bool is_power_of_two(std::size_t n) {
    // 0 は 2 の冪ではない
    if (n == 0) {
        return false;
    }
    // 2 の冪は立っているビットが 1 つだけなので、n-1 との積が 0 になる
    return (n & (n - 1)) == 0;
}

/*
{
  "責務": { "fft_in_place": "2 の冪の複素数列を、指数の符号を指定して破壊的に変換する（Cooley-Tukey の基数 2）" },
  "処理": [
    "長さが 2 の冪か確かめ、違えば std::invalid_argument を投げる",
    "ビット反転の順に要素を並べ替える",
    "長さ 2, 4, ... n の段ごとに回転因子を作り、バタフライ演算を行う"
  ],
  "引数": {
    "data": "変換する複素数列。結果で上書きされる",
    "sign": "指数の符号。順変換は -1、逆変換は +1"
  },
  "戻り値": {},
  "副作用": {
    "data": "列の内容を変換結果で上書きする"
  },
  "エラー": {
    "std::invalid_argument": "長さが 2 の冪でない（0 を含む）"
  },
  "補足": [
    "回転因子は段ごとに std::polar で直接求め、掛け算の繰り返しによる誤差の蓄積を避ける"
  ]
}
*/
inline void fft_in_place(std::vector<Complex>& data, int sign) {
    const std::size_t n = data.size();
    if (!is_power_of_two(n)) {
        throw std::invalid_argument("jp_fft: 長さは 2 の冪である必要があります");
    }

    // ビット反転の順に並べ替える（i と反転後の添字 j を同時に進める）
    for (std::size_t i = 1, j = 0; i < n; ++i) {
        std::size_t bit = n >> 1;
        for (; j & bit; bit >>= 1) {
            j ^= bit;
        }
        j ^= bit;
        if (i < j) {
            std::swap(data[i], data[j]);
        }
    }

    const double pi = 3.14159265358979323846;
    // 段の長さ len を 2 から n まで 2 倍しながら変換する
    for (std::size_t len = 2; len <= n; len <<= 1) {
        const std::size_t half = len / 2;
        // この段の回転因子 w^k（k = 0 から half-1）
        std::vector<Complex> twiddle(half);
        for (std::size_t k = 0; k < half; ++k) {
            const double angle = sign * 2.0 * pi * static_cast<double>(k) / static_cast<double>(len);
            twiddle[k] = std::polar(1.0, angle);
        }
        // 長さ len の各ブロックにバタフライ演算を適用する
        for (std::size_t start = 0; start < n; start += len) {
            for (std::size_t k = 0; k < half; ++k) {
                // 前半の値と、回転因子を掛けた後半の値
                const Complex u = data[start + k];
                const Complex v = data[start + k + half] * twiddle[k];
                data[start + k] = u + v;
                data[start + k + half] = u - v;
            }
        }
    }
}

}  // namespace detail

/*
{
  "責務": { "fft_transform": "複素数列の順変換（離散フーリエ変換、指数の符号は負）を求める" },
  "処理": [
    "入力を複製する",
    "detail::fft_in_place を符号 -1 で呼び、基数 2 の FFT を行う",
    "結果を返す"
  ],
  "引数": {
    "input": "変換する複素数列。長さは 2 の冪"
  },
  "戻り値": {
    "spectrum": "同じ長さの周波数成分の列。X[m] = sum x[k] exp(-2πi mk/n)"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "長さが 2 の冪でない（空の列を含む）"
  },
  "補足": [
    "入力は変更しない",
    "計算量は O(n log n)"
  ]
}
*/
inline std::vector<Complex> fft_transform(const std::vector<Complex>& input) {
    std::vector<Complex> out(input);
    detail::fft_in_place(out, -1);
    return out;
}

/*
{
  "責務": { "fft_inverse": "順変換の逆変換を求める。1/n の正規化を行う" },
  "処理": [
    "入力を複製する",
    "detail::fft_in_place を符号 +1 で呼ぶ",
    "全要素を 1/n 倍して返す"
  ],
  "引数": {
    "spectrum": "周波数成分の列。長さは 2 の冪"
  },
  "戻り値": {
    "signal": "元の時間領域の列。fft_transform の結果を渡すと入力に戻る（誤差は許容範囲内）"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "長さが 2 の冪でない（空の列を含む）"
  },
  "補足": [
    "入力は変更しない",
    "計算量は O(n log n)"
  ]
}
*/
inline std::vector<Complex> fft_inverse(const std::vector<Complex>& spectrum) {
    std::vector<Complex> out(spectrum);
    detail::fft_in_place(out, +1);
    // 逆変換の 1/n 正規化（長さは fft_in_place の検査で 1 以上と確定している）
    const double scale = 1.0 / static_cast<double>(out.size());
    for (Complex& x : out) {
        x *= scale;
    }
    return out;
}

/*
{
  "責務": { "高速フーリエ変換": "fft_transform の日本語の別名" },
  "処理": ["fft_transform にそのまま委譲する"],
  "引数": {
    "input": "変換する複素数列。長さは 2 の冪"
  },
  "戻り値": {
    "spectrum": "周波数成分の列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "長さが 2 の冪でない"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::vector<Complex> 高速フーリエ変換(const std::vector<Complex>& input) {
    return fft_transform(input);
}

/*
{
  "責務": { "逆高速フーリエ変換": "fft_inverse の日本語の別名" },
  "処理": ["fft_inverse にそのまま委譲する"],
  "引数": {
    "spectrum": "周波数成分の列。長さは 2 の冪"
  },
  "戻り値": {
    "signal": "元の時間領域の列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "長さが 2 の冪でない"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::vector<Complex> 逆高速フーリエ変換(const std::vector<Complex>& spectrum) {
    return fft_inverse(spectrum);
}

}  // namespace jp_fft
