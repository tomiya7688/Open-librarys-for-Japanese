#include <cmath>
#include <cstddef>
#include <cstdio>
#include <vector>

#include "jp_fft.hpp"

/*
{
  "責務": { "print_spectrum": "複素数列の周波数成分の振幅を標準出力へ表示する" },
  "処理": [
    "各要素の振幅 |X[m]| を求める",
    "番号と振幅を 1 行ずつ表示する"
  ],
  "引数": {
    "spectrum": "表示する周波数成分の列"
  },
  "戻り値": {},
  "副作用": { "標準出力": "番号と振幅を表示する" },
  "エラー": {},
  "補足": ["振幅が 0.5 未満の成分は省略する"]
}
*/
void print_spectrum(const std::vector<jp_fft::Complex>& spectrum) {
    for (std::size_t m = 0; m < spectrum.size(); ++m) {
        const double magnitude = std::abs(spectrum[m]);
        // 振幅の小さい成分（丸め誤差）は表示しない
        if (magnitude < 0.5) {
            continue;
        }
        std::printf("m=%zu\t|X|=%.3f\n", m, magnitude);
    }
}

int main() {
    // 長さ 8 の余弦波 cos(2π·3k/8) を作る
    const std::size_t n = 8;
    std::vector<jp_fft::Complex> signal(n);
    for (std::size_t k = 0; k < n; ++k) {
        signal[k] = std::cos(2.0 * 3.14159265358979323846 * 3.0 * static_cast<double>(k) / static_cast<double>(n));
    }

    // 周波数成分（m = 3 と 5 に振幅 4 が出る）
    const std::vector<jp_fft::Complex> spectrum = jp_fft::高速フーリエ変換(signal);
    print_spectrum(spectrum);

    // 逆変換で元の列に戻ることを確かめる
    const std::vector<jp_fft::Complex> back = jp_fft::逆高速フーリエ変換(spectrum);
    double max_error = 0.0;
    for (std::size_t k = 0; k < n; ++k) {
        max_error = std::fmax(max_error, std::abs(back[k] - signal[k]));
    }
    std::printf("roundtrip max error: %.3e\n", max_error);
    return 0;
}
