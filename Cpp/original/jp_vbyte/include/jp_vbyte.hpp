#pragma once

#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace jp_vbyte {

namespace detail {

// 1 バイトで運べるデータ部のビット数（下位 7 ビット）
constexpr unsigned kPayloadBits = 7U;
// 継続フラグ（最上位ビット）を立てるための値
constexpr std::uint8_t kContinueFlag = 0x80U;
// データ部を取り出すためのマスク（下位 7 ビット）
constexpr std::uint8_t kPayloadMask = 0x7FU;
// 64 ビットの値を表す最大のバイト数（7 ビット × 9 = 63 ビットと、残りの 1 ビット）
constexpr std::size_t kMaxBytesPerValue = 10U;

/*
{
  "責務": { "append_one": "1 つの値を VByte の並びとして出力の末尾へ追加する" },
  "処理": [
    "下位 7 ビットを取り出し、残りが 0 でなければ継続フラグを付けて追加する",
    "残りを 7 ビット右へずらし、残りが 0 になるまで繰り返す",
    "最後のバイトには継続フラグを付けない"
  ],
  "引数": {
    "value": "符号化する 64 ビットの符号なし整数",
    "out": "バイトを追加する出力の列"
  },
  "戻り値": [],
  "副作用": { "出力の列": "value の VByte 表現を末尾へ追加する" },
  "エラー": {},
  "補足": ["0 は 1 バイトの 0x00 として追加する"]
}
*/
inline void append_one(std::uint64_t value, std::vector<std::uint8_t>& out) {
    // 残りの値が 0 になるまで、下位 7 ビットずつ取り出す
    while (true) {
        const auto payload = static_cast<std::uint8_t>(value & kPayloadMask);
        value >>= kPayloadBits;
        if (value == 0U) {
            // 最後のバイトは継続フラグを付けない
            out.push_back(payload);
            return;
        }
        out.push_back(static_cast<std::uint8_t>(payload | kContinueFlag));
    }
}

}  // namespace detail

/*
{
  "責務": { "vbyte_encode": "符号なし整数の列を、可変長バイト（VByte）の並びへ符号化する" },
  "処理": [
    "出力の列を空にして、値を先頭から順に 1 つずつ符号化する",
    "各値は下位 7 ビットずつのバイトに分け、継続フラグで続きの有無を示す",
    "小さい値ほど少ないバイトで表される"
  ],
  "引数": {
    "values": "符号化する 64 ビットの符号なし整数の列"
  },
  "戻り値": {
    "bytes": "符号化したバイトの列。値の順に連結された並び"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "例: 128 は {0x80, 0x01} になる",
    "日本語の別名は 可変長符号化"
  ]
}
*/
inline std::vector<std::uint8_t> vbyte_encode(const std::vector<std::uint64_t>& values) {
    std::vector<std::uint8_t> bytes;
    // 各値は高々 10 バイトになるため、値の数の目安で領域を確保する
    bytes.reserve(values.size());
    for (const std::uint64_t value : values) {
        detail::append_one(value, bytes);
    }
    return bytes;
}

/*
{
  "責務": { "vbyte_decode": "可変長バイト（VByte）の並びを、符号なし整数の列へ復号する" },
  "処理": [
    "先頭から、継続フラグが立つ間はバイトを読み、7 ビットずつ下位から組み立てる",
    "継続フラグのないバイトで 1 つの値が終わり、次の値の読み取りへ進む",
    "読むバイトが 10 を超えたら過長として例外にする",
    "10 バイト目はデータ部が 1 ビットを超える場合、64 ビットを超えるため例外にする",
    "入力の終わりまで継続フラグが残っていれば、途中で切れているため例外にする"
  ],
  "引数": {
    "bytes": "復号するバイトの列"
  },
  "戻り値": {
    "values": "復号した 64 ビットの符号なし整数の列。入力の順"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "途中で入力が切れている場合、または 1 つの値が 10 バイトを超える、または 64 ビットを超える場合"
  },
  "補足": [
    "空の入力は空の列を返す",
    "日本語の別名は 可変長復号"
  ]
}
*/
inline std::vector<std::uint64_t> vbyte_decode(const std::vector<std::uint8_t>& bytes) {
    std::vector<std::uint64_t> values;
    std::size_t pos = 0;
    while (pos < bytes.size()) {
        std::uint64_t value = 0;
        unsigned shift = 0;
        std::size_t count = 0;
        // 1 つの値を、継続フラグのないバイトまで読む
        while (true) {
            if (pos >= bytes.size()) {
                throw std::invalid_argument("vbyte_decode: 入力が途中で切れています");
            }
            if (count >= detail::kMaxBytesPerValue) {
                throw std::invalid_argument("vbyte_decode: 10 バイトを超える過長の値です");
            }
            const std::uint8_t byte = bytes[pos];
            ++pos;
            ++count;
            const auto payload = static_cast<std::uint64_t>(byte & detail::kPayloadMask);
            // 10 バイト目は残りの 1 ビットだけが有効で、それを超えると 64 ビットを超える
            if (count == detail::kMaxBytesPerValue && payload > 1U) {
                throw std::invalid_argument("vbyte_decode: 64 ビットを超える値です");
            }
            value |= payload << shift;
            shift += detail::kPayloadBits;
            if ((byte & detail::kContinueFlag) == 0U) {
                break;
            }
        }
        values.push_back(value);
    }
    return values;
}

/*
{
  "責務": { "可変長符号化": "vbyte_encode の日本語の別名であり、同じ符号化を行う" },
  "処理": [
    "vbyte_encode にそのまま委譲する"
  ],
  "引数": {
    "values": "符号化する 64 ビットの符号なし整数の列"
  },
  "戻り値": {
    "bytes": "符号化したバイトの列"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["英語名の vbyte_encode と同じ結果になる"]
}
*/
inline std::vector<std::uint8_t> 可変長符号化(const std::vector<std::uint64_t>& values) {
    return vbyte_encode(values);
}

/*
{
  "責務": { "可変長復号": "vbyte_decode の日本語の別名であり、同じ復号を行う" },
  "処理": [
    "vbyte_decode にそのまま委譲する"
  ],
  "引数": {
    "bytes": "復号するバイトの列"
  },
  "戻り値": {
    "values": "復号した 64 ビットの符号なし整数の列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "vbyte_decode と同じ条件で送出される"
  },
  "補足": ["英語名の vbyte_decode と同じ結果になる"]
}
*/
inline std::vector<std::uint64_t> 可変長復号(const std::vector<std::uint8_t>& bytes) {
    return vbyte_decode(bytes);
}

}  // namespace jp_vbyte
