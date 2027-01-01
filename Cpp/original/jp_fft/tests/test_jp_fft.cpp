#include <cmath>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <vector>

#include "jp_fft.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_impl": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "line": "検査を書いた行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_impl(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL (line %d): %s\n", line, expr);
    }
}

// 条件を検査する。失敗時は式と行番号を表示する
#define CHECK(cond) check_impl((cond), #cond, __LINE__)

/*
{
  "責務": { "near": "2 つの複素数が許容誤差の範囲で等しいかを判定する" },
  "処理": ["差の絶対値が eps 以下かを返す"],
  "引数": {
    "a": "比較する複素数",
    "b": "比較する複素数",
    "eps": "許容誤差"
  },
  "戻り値": {
    "ok": "誤差が eps 以下なら真"
  },
  "副作用": {},
  "エラー": {},
  "補足": []
}
*/
bool near(const jp_fft::Complex& a, const jp_fft::Complex& b, double eps) {
    return std::abs(a - b) <= eps;
}

/*
{
  "責務": { "make_random_signal": "実部と虚部が -1 から 1 の乱数からなる複素数列を作る" },
  "処理": [
    "長さ n の列を用意する",
    "各要素の実部と虚部を一様乱数で決める"
  ],
  "引数": {
    "rng": "乱数生成器（呼び出し側が種を決める）",
    "n": "作る列の長さ"
  },
  "戻り値": {
    "signal": "作った複素数列"
  },
  "副作用": { "乱数生成器": "状態を進める" },
  "エラー": {},
  "補足": []
}
*/
std::vector<jp_fft::Complex> make_random_signal(std::mt19937& rng, std::size_t n) {
    std::uniform_real_distribution<double> dist(-1.0, 1.0);
    std::vector<jp_fft::Complex> signal(n);
    for (jp_fft::Complex& x : signal) {
        const double re = dist(rng);
        const double im = dist(rng);
        x = jp_fft::Complex(re, im);
    }
    return signal;
}

// 既知の余弦波 cos(2π·3k/8) の周波数成分が、m = 3 と 5 に振幅 4 で現れることを確かめる
void test_known_cosine() {
    const std::size_t n = 8;
    std::vector<jp_fft::Complex> signal(n);
    for (std::size_t k = 0; k < n; ++k) {
        signal[k] = std::cos(2.0 * 3.14159265358979323846 * 3.0 * static_cast<double>(k) / static_cast<double>(n));
    }
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    const double eps = 1e-9;
    for (std::size_t m = 0; m < n; ++m) {
        // 周波数 3 と 5（= -3）だけが振幅 4 を持ち、他は 0 になる
        const double expected = (m == 3 || m == 5) ? 4.0 : 0.0;
        CHECK(std::abs(std::abs(spectrum[m]) - expected) <= eps);
        // 実数の入力（余弦波）なので、周波数成分の虚部は 0 になる
        CHECK(std::abs(spectrum[m].imag()) <= eps);
    }
}

// 単位インパルスの変換は全ての周波数で 1 になる
void test_impulse() {
    std::vector<jp_fft::Complex> signal(16, jp_fft::Complex(0.0, 0.0));
    signal[0] = jp_fft::Complex(1.0, 0.0);
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    for (const jp_fft::Complex& x : spectrum) {
        CHECK(near(x, jp_fft::Complex(1.0, 0.0), 1e-12));
    }
}

// 定数列の変換は直流成分だけが n になり、他は 0 になる
void test_constant() {
    const std::size_t n = 4;
    std::vector<jp_fft::Complex> signal(n, jp_fft::Complex(1.0, 0.0));
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    CHECK(near(spectrum[0], jp_fft::Complex(4.0, 0.0), 1e-12));
    for (std::size_t m = 1; m < n; ++m) {
        CHECK(near(spectrum[m], jp_fft::Complex(0.0, 0.0), 1e-12));
    }
}

// 2 の冪の長さの乱数列で、順変換と逆変換の往復が入力に戻る
void test_roundtrip() {
    std::mt19937 rng(20261224u);
    for (std::size_t n = 1; n <= 1024; n <<= 1) {
        const std::vector<jp_fft::Complex> signal = make_random_signal(rng, n);
        const std::vector<jp_fft::Complex> back = jp_fft::fft_inverse(jp_fft::fft_transform(signal));
        CHECK(back.size() == signal.size());
        bool all_near = back.size() == signal.size();
        for (std::size_t k = 0; k < signal.size() && k < back.size(); ++k) {
            all_near = all_near && near(back[k], signal[k], 1e-9);
        }
        CHECK(all_near);
    }
}

// パーセバルの等式（sum |x|^2 * n = sum |X|^2）が成り立つ
void test_parseval() {
    std::mt19937 rng(7u);
    const std::size_t n = 256;
    const std::vector<jp_fft::Complex> signal = make_random_signal(rng, n);
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    double time_energy = 0.0;
    double freq_energy = 0.0;
    for (std::size_t k = 0; k < n; ++k) {
        time_energy += std::norm(signal[k]);
        freq_energy += std::norm(spectrum[k]);
    }
    CHECK(std::abs(freq_energy - time_energy * static_cast<double>(n)) <= 1e-6 * freq_energy);
}

// 長さが 2 の冪でない列（0 を含む）は std::invalid_argument を投げる
void test_invalid_length() {
    const std::size_t bad_sizes[] = {0, 3, 5, 6, 12};
    for (std::size_t n : bad_sizes) {
        bool threw_forward = false;
        bool threw_inverse = false;
        try {
            jp_fft::fft_transform(std::vector<jp_fft::Complex>(n));
        } catch (const std::invalid_argument&) {
            threw_forward = true;
        }
        try {
            jp_fft::fft_inverse(std::vector<jp_fft::Complex>(n));
        } catch (const std::invalid_argument&) {
            threw_inverse = true;
        }
        CHECK(threw_forward);
        CHECK(threw_inverse);
    }
}

// 長さ 1 の列は変換しても変わらない
void test_single_element() {
    const std::vector<jp_fft::Complex> signal = {jp_fft::Complex(2.5, -1.0)};
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    CHECK(spectrum.size() == 1);
    CHECK(near(spectrum[0], signal[0], 1e-12));
    CHECK(near(jp_fft::fft_inverse(spectrum)[0], signal[0], 1e-12));
}

// 日本語の別名が、英語名と同じ結果を返す
void test_japanese_alias() {
    std::mt19937 rng(11u);
    const std::vector<jp_fft::Complex> signal = make_random_signal(rng, 32);
    const std::vector<jp_fft::Complex> spectrum = jp_fft::fft_transform(signal);
    const std::vector<jp_fft::Complex> alias_spectrum = jp_fft::高速フーリエ変換(signal);
    CHECK(alias_spectrum == spectrum);
    CHECK(jp_fft::逆高速フーリエ変換(alias_spectrum) == jp_fft::fft_inverse(spectrum));
}

}  // namespace

int main() {
    test_known_cosine();
    test_impulse();
    test_constant();
    test_roundtrip();
    test_parseval();
    test_invalid_length();
    test_single_element();
    test_japanese_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
