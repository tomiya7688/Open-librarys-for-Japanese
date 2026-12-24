#ifndef OLJ_JP_BITPACK_HPP
#define OLJ_JP_BITPACK_HPP

#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace jp_bitpack {

/*
{
  "責務": { "check_width": "ビット幅が 1 以上 64 以下であることを確かめる" },
  "処理": [
    "width が 1 未満または 64 より大きければ std::invalid_argument を投げる"
  ],
  "引数": {
    "width": "検査するビット幅"
  },
  "戻り値": [],
  "副作用": {},
  "エラー": { "std::invalid_argument": "width が範囲外のとき" },
  "補足": ["bitpack_encode と bitpack_decode の最初に呼ぶ"]
}
*/
inline void check_width(std::size_t width) {
    if (width < 1 || width > 64) {
        throw std::invalid_argument("jp_bitpack: width は 1 以上 64 以下にしてください");
    }
}

/*
{
  "責務": { "fits_width": "値が指定したビット幅に収まるかを調べる" },
  "処理": [
    "幅が 64 なら常に収まる",
    "それ以外は、幅より上の位がすべて 0 なら収まる"
  ],
  "引数": {
    "value": "調べる値",
    "width": "ビット幅（1 以上 64 以下であること）"
  },
  "戻り値": { "fits": "収まれば true、収まらなければ false" },
  "副作用": {},
  "エラー": {},
  "補足": ["width の範囲は呼び出し側で確かめてある前提"]
}
*/
inline bool fits_width(std::uint64_t value, std::size_t width) {
    if (width >= 64) {
        return true;
    }
    return (value >> width) == 0;
}

/*
{
  "責務": { "bitpack_encode": "整数の列を、指定したビット幅で上位ビットから順に詰めた bytes を返す" },
  "処理": [
    "width を検査し、各値が width ビットに収まるかを確かめる",
    "必要なバイト数（ビット数の切り上げ）を求め、0 で埋めた bytes を用意する",
    "各値を上位ビットから順に、bytes の次の空きビットへ書く",
    "最後のバイトの余ったビットは 0 のままにする"
  ],
  "引数": {
    "values": "詰める値の列（各値は width ビットに収まること）",
    "width": "1 個の値に使うビット数（1 以上 64 以下）"
  },
  "戻り値": { "bytes": "詰めた結果。ビッグエンディアンのビット順で、末尾の余りは 0" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "width が 1 未満または 64 より大きいとき",
    "std::out_of_range": "値が width ビットに収まらないとき",
    "std::length_error": "ビット数が std::size_t で表せないほど大きいとき"
  },
  "補足": [
    "例: 幅 4 で 1, 2 を詰めると bytes は 0x12 になる",
    "値の数 0 のときは空の bytes を返す"
  ]
}
*/
inline std::vector<std::uint8_t> bitpack_encode(const std::vector<std::uint64_t>& values, std::size_t width) {
    check_width(width);

    for (std::size_t i = 0; i < values.size(); ++i) {
        if (!fits_width(values[i], width)) {
            throw std::out_of_range("jp_bitpack: 値が width ビットに収まりません（位置 " + std::to_string(i) + "）");
        }
    }

    // ビット数の計算がオーバーフローしないことを確かめる（切り上げの +7 も含む）
    const std::size_t max_bits_safe = std::numeric_limits<std::size_t>::max() - 7;
    if (values.size() > max_bits_safe / width) {
        throw std::length_error("jp_bitpack: ビット数が大きすぎます");
    }

    const std::size_t total_bits = values.size() * width;
    const std::size_t total_bytes = (total_bits + 7) / 8;
    std::vector<std::uint8_t> bytes(total_bytes, 0);

    // 次に書くビットの位置（先頭からの通し番号）
    std::size_t pos = 0;
    for (const std::uint64_t value : values) {
        // 上位ビットから順に 1 ビットずつ書く
        for (std::size_t k = width; k-- > 0;) {
            if (((value >> k) & 1u) != 0) {
                bytes[pos / 8] = static_cast<std::uint8_t>(bytes[pos / 8] | (0x80u >> (pos % 8)));
            }
            ++pos;
        }
    }
    return bytes;
}

/*
{
  "責務": { "bitpack_decode": "bytes から、指定したビット幅の値を count 個取り出す" },
  "処理": [
    "width を検査する",
    "必要なビット数（count * width）が bytes の持つビット数以内かを確かめる",
    "先頭から width ビットずつ読み、上位ビットから順に値を組み立てる"
  ],
  "引数": {
    "bytes": "詰められたバイト列（bitpack_encode の戻り値の形式）",
    "width": "1 個の値に使うビット数（1 以上 64 以下）",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "取り出した値の列（長さ count）" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "width が範囲外、または bytes が count 個分に足りないとき"
  },
  "補足": [
    "bytes の末尾の余りビットは読まない",
    "count が 0 のときは空の列を返す"
  ]
}
*/
inline std::vector<std::uint64_t> bitpack_decode(const std::vector<std::uint8_t>& bytes, std::size_t width, std::size_t count) {
    check_width(width);

    // bytes が持つビット数（SIZE_MAX を超える場合は SIZE_MAX に丸める）
    const std::size_t max_size = std::numeric_limits<std::size_t>::max();
    const std::size_t available_bits = bytes.size() > max_size / 8 ? max_size : bytes.size() * 8;
    if (count > available_bits / width) {
        throw std::invalid_argument("jp_bitpack: bytes が足りません");
    }

    std::vector<std::uint64_t> values(count, 0);

    // 次に読むビットの位置（先頭からの通し番号）
    std::size_t pos = 0;
    for (std::size_t i = 0; i < count; ++i) {
        std::uint64_t value = 0;
        // 上位ビットから順に 1 ビットずつ読んで組み立てる
        for (std::size_t k = 0; k < width; ++k) {
            const std::uint64_t bit = (bytes[pos / 8] >> (7 - (pos % 8))) & 1u;
            value = (value << 1) | bit;
            ++pos;
        }
        values[i] = value;
    }
    return values;
}

/*
{
  "責務": { "ビット詰め": "bitpack_encode の日本語の別名" },
  "処理": ["bitpack_encode に、引数をそのまま渡して結果を返す"],
  "引数": {
    "values": "詰める値の列",
    "width": "1 個の値に使うビット数（1 以上 64 以下）"
  },
  "戻り値": { "bytes": "bitpack_encode と同じ結果" },
  "副作用": {},
  "エラー": { "bitpack_encode と同じ": "同じ例外を投げる" },
  "補足": ["同名の inline 関数として提供する"]
}
*/
inline std::vector<std::uint8_t> ビット詰め(const std::vector<std::uint64_t>& values, std::size_t width) {
    return bitpack_encode(values, width);
}

/*
{
  "責務": { "ビット展開": "bitpack_decode の日本語の別名" },
  "処理": ["bitpack_decode に、引数をそのまま渡して結果を返す"],
  "引数": {
    "bytes": "詰められたバイト列",
    "width": "1 個の値に使うビット数（1 以上 64 以下）",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "bitpack_decode と同じ結果" },
  "副作用": {},
  "エラー": { "bitpack_decode と同じ": "同じ例外を投げる" },
  "補足": ["同名の inline 関数として提供する"]
}
*/
inline std::vector<std::uint64_t> ビット展開(const std::vector<std::uint8_t>& bytes, std::size_t width, std::size_t count) {
    return bitpack_decode(bytes, width, count);
}

}  // namespace jp_bitpack

#endif  // OLJ_JP_BITPACK_HPP
