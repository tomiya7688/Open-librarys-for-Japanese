#ifndef JP_ADLER32_HPP
#define JP_ADLER32_HPP

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <string_view>

namespace jp_adler32 {

namespace detail {

// 法。RFC 1950 の Adler-32 で定められた 65521（65536 以下の最大の素数）
inline constexpr std::uint32_t kModulus = 65521U;

// 法を取らずに加算してよいバイト数の上限。これを超えると 32 ビットの和が溢れるため、この長さごとに法を取る
inline constexpr std::size_t kChunkLimit = 5552U;

}  // namespace detail

/*
{
  "責務": { "adler32_update": "前回の Adler-32 の値に続けて、バイト列を加えた値を返す" },
  "処理": [
    "adler の下位 16 ビットを a、上位 16 ビットを b として、法で割った余りに直す",
    "データを 5552 バイトずつの区間に分ける",
    "区間ごとに各バイトを unsigned char として a に加え、a を b に加える",
    "区間の終わりに a と b をそれぞれ法で割った余りにする",
    "a と b を (b << 16) | a にまとめて返す"
  ],
  "引数": {
    "adler": "前回までの Adler-32 の値。空から始めるときは 1",
    "data": "加えるバイト列。空でもよい"
  },
  "戻り値": { "value": "adler の後に data を加えた Adler-32 の値（std::uint32_t）" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "32 ビットの和が溢れないよう、b は 5552 バイトごとに法を取る（zlib と同じ区切り）",
    "adler32(data) は adler32_update(1, data) と一致する"
  ]
}
*/
inline std::uint32_t adler32_update(std::uint32_t adler, std::string_view data) {
    // 下位 16 ビットが a、上位 16 ビットが b。法を超える値が来ても正しく扱えるよう先に法を取る
    std::uint32_t a = (adler & 0xFFFFU) % detail::kModulus;
    std::uint32_t b = ((adler >> 16U) & 0xFFFFU) % detail::kModulus;

    std::size_t pos = 0;
    while (pos < data.size()) {
        // 今回の区間の終わり（含まない）
        const std::size_t end = std::min(data.size(), pos + detail::kChunkLimit);
        for (; pos < end; ++pos) {
            // バイトは符号付きの char ではなく unsigned char として加える
            a += static_cast<unsigned char>(data[pos]);
            b += a;
        }
        // 区間ごとに法を取り、次の区間で和が溢れないようにする
        a %= detail::kModulus;
        b %= detail::kModulus;
    }
    return (b << 16U) | a;
}

/*
{
  "責務": { "adler32": "バイト列全体の Adler-32 の値を、初期値 1 から計算して返す" },
  "処理": [
    "初期値 1 を指定して adler32_update を呼ぶ"
  ],
  "引数": {
    "data": "計算するバイト列。空でもよい"
  },
  "戻り値": { "value": "data の Adler-32 の値（空なら 1）" },
  "副作用": {},
  "エラー": {},
  "補足": ["例: adler32(\"Wikipedia\") は 0x11E60398"]
}
*/
inline std::uint32_t adler32(std::string_view data) {
    return adler32_update(1U, data);
}

/*
{
  "責務": { "アドラー32": "adler32 の日本語の別名。バイト列全体の Adler-32 の値を返す" },
  "処理": [
    "adler32(data) を呼び、その値を返す"
  ],
  "引数": {
    "data": "計算するバイト列。空でもよい"
  },
  "戻り値": { "value": "data の Adler-32 の値（空なら 1）" },
  "副作用": {},
  "エラー": {},
  "補足": ["adler32 と同じ結果を返す"]
}
*/
inline std::uint32_t アドラー32(std::string_view data) {
    return adler32(data);
}

/*
{
  "責務": { "アドラー32更新": "adler32_update の日本語の別名。前回の値に続けて計算した値を返す" },
  "処理": [
    "adler32_update(adler, data) を呼び、その値を返す"
  ],
  "引数": {
    "adler": "前回までの Adler-32 の値。空から始めるときは 1",
    "data": "加えるバイト列。空でもよい"
  },
  "戻り値": { "value": "adler の後に data を加えた Adler-32 の値" },
  "副作用": {},
  "エラー": {},
  "補足": ["adler32_update と同じ結果を返す"]
}
*/
inline std::uint32_t アドラー32更新(std::uint32_t adler, std::string_view data) {
    return adler32_update(adler, data);
}

}  // namespace jp_adler32

#endif  // JP_ADLER32_HPP
