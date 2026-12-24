#pragma once

#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace jp_zigzag_varint {

/*
{
  "責務": { "zigzag_encode": "符号付き 64 ビットの整数を、絶対値の小さいものほど小さい符号なし 64 ビットへ写像する" },
  "処理": [
    "値を符号なし 64 ビットとして扱い、1 ビット左へずらす",
    "負の値なら全ビットを反転する（符号ビットを下位へ回す）",
    "左シフトは uint64_t で行い、符号付きオーバーフローを起こさない"
  ],
  "引数": {
    "v": "符号化する符号付き 64 ビットの整数（INT64_MIN から INT64_MAX まで）"
  },
  "戻り値": { "u": "ZigZag 符号化された値。0 → 0、-1 → 1、1 → 2、-2 → 3 の順に対応する" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "符号付き 64 ビットの全範囲で zigzag_decode と可逆",
    "v >> 63 を使わず、符号の判定で全ビットの反転を決める（処理系依存の動作を避けるため）"
  ]
}
*/
inline std::uint64_t zigzag_encode(std::int64_t v) {
    // 符号なしへ変換してから 1 ビット左へずらす（uint64_t の左シフトは定義された動作）
    const std::uint64_t shifted = static_cast<std::uint64_t>(v) << 1U;
    // 負の値なら全ビットを 1 にして反転し、符号を下位へ回す
    const std::uint64_t mask = (v < 0) ? ~static_cast<std::uint64_t>(0) : static_cast<std::uint64_t>(0);
    return shifted ^ mask;
}

/*
{
  "責務": { "zigzag_decode": "ZigZag 符号化された符号なし 64 ビットの値を、元の符号付き 64 ビットの整数へ戻す" },
  "処理": [
    "下位 1 ビットを符号、残りを大きさとして取り出す",
    "符号なしなら大きさをそのまま返す",
    "負なら大きさに 1 を足して符号を付ける（-大きさ - 1）"
  ],
  "引数": {
    "u": "zigzag_encode の結果となる符号なし 64 ビットの値"
  },
  "戻り値": { "v": "元の符号付き 64 ビットの整数" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "大きさは最大で 2^63 - 1 のため、int64_t への変換と符号の付与で範囲外にならない",
    "u の上位のビットは任意の値を取れ、すべての u が有効な符号付き値に写る"
  ]
}
*/
inline std::int64_t zigzag_decode(std::uint64_t u) {
    // 1 ビット右へずらして大きさを取り出す（最大 2^63 - 1 で int64_t に収まる）
    const std::uint64_t magnitude = u >> 1U;
    if ((u & 1U) == 0U) {
        // 下位ビットが 0 なら非負の値
        return static_cast<std::int64_t>(magnitude);
    }
    // 下位ビットが 1 なら負の値。-magnitude - 1 は INT64_MIN を超えないため安全
    return -static_cast<std::int64_t>(magnitude) - 1;
}

/*
{
  "責務": { "varint_encode": "符号なし 64 ビットの値の列を LEB128 の可変長バイト列へ変換する" },
  "処理": [
    "各値を下位の 7 ビットから順に取り出す",
    "まだ残りがあるバイトには継続ビット 0x80 を立てる",
    "値の列を先頭から順に連結し、区切りは入れない"
  ],
  "引数": {
    "values": "符号化する符号なし 64 ビットの値の列"
  },
  "戻り値": { "bytes": "連結された LEB128 のバイト列。値 1 つにつき 1 から 10 バイト" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "小さい値ほど短いバイト列になる",
    "個数は varint_decode の count で与えるため、区切りを持たない"
  ]
}
*/
inline std::vector<std::uint8_t> varint_encode(const std::vector<std::uint64_t>& values) {
    std::vector<std::uint8_t> bytes;
    // 各値は最大 10 バイトのため、値の個数を下限の目安として確保する
    bytes.reserve(values.size());
    for (const std::uint64_t value : values) {
        // 残りの値を、下位から 7 ビットずつ取り出す
        std::uint64_t rest = value;
        while (rest >= 0x80U) {
            // 継続ビットを立てて、7 ビット分を書き出す
            bytes.push_back(static_cast<std::uint8_t>((rest & 0x7FU) | 0x80U));
            rest >>= 7U;
        }
        // 最後のバイトは継続ビットを立てずに書き出す
        bytes.push_back(static_cast<std::uint8_t>(rest));
    }
    return bytes;
}

/*
{
  "責務": { "varint_decode": "LEB128 のバイト列から、指定した個数の符号なし 64 ビットの値を取り出す" },
  "処理": [
    "先頭から 1 つの値を、継続ビットが 0 のバイトまで読む",
    "読んだ 7 ビットずつを、下位から順に値へ積む",
    "count 個の値を取り出すまで繰り返す"
  ],
  "引数": {
    "bytes": "LEB128 のバイト列",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "取り出した符号なし 64 ビットの値の列（長さは count）" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "入力が途中で終わる場合、1 つの値が 10 バイトを超える場合、または 10 バイト目が 64 ビットに収まらない場合"
  },
  "補足": [
    "bytes の末尾に余りがあっても、count 個を取り出した時点で読むのを止める",
    "確保量は bytes の大きさを上限にし、大きな count を与えても過大な確保をしない"
  ]
}
*/
inline std::vector<std::uint64_t> varint_decode(const std::vector<std::uint8_t>& bytes, std::size_t count) {
    std::vector<std::uint64_t> values;
    // 1 つの値は 1 バイト以上のため、入力の大きさを確保量の上限にする
    values.reserve(count < bytes.size() ? count : bytes.size());
    std::size_t pos = 0;
    for (std::size_t n = 0; n < count; ++n) {
        std::uint64_t value = 0;
        // 1 つの値を、継続ビットが 0 のバイトまで読む
        for (std::size_t i = 0;; ++i) {
            if (pos >= bytes.size()) {
                throw std::invalid_argument("可変長整数の入力が途中で終わっています");
            }
            const std::uint8_t byte = bytes[pos];
            ++pos;
            const std::uint64_t payload = static_cast<std::uint64_t>(byte & 0x7FU);
            // 10 バイト目（i == 9）は 1 ビットだけが 64 ビットに収まる
            if (i == 9 && payload > 1U) {
                throw std::invalid_argument("可変長整数の値が 64 ビットに収まりません");
            }
            value |= payload << (7U * i);
            if ((byte & 0x80U) == 0U) {
                break;
            }
            // 10 バイト目も継続ビットが立っていれば、10 バイトを超える
            if (i == 9) {
                throw std::invalid_argument("可変長整数の値が 10 バイトを超えています");
            }
        }
        values.push_back(value);
    }
    return values;
}

/*
{
  "責務": { "ジグザグ符号化": "zigzag_encode の日本語の別名" },
  "処理": ["zigzag_encode(v) の結果を返す"],
  "引数": {
    "v": "符号化する符号付き 64 ビットの整数"
  },
  "戻り値": { "u": "ZigZag 符号化された符号なし 64 ビットの値" },
  "副作用": {},
  "エラー": {},
  "補足": ["識別子の一覧は設計書の公開関数の表に従う"]
}
*/
inline std::uint64_t ジグザグ符号化(std::int64_t v) {
    return zigzag_encode(v);
}

/*
{
  "責務": { "ジグザグ復号": "zigzag_decode の日本語の別名" },
  "処理": ["zigzag_decode(u) の結果を返す"],
  "引数": {
    "u": "zigzag_encode の結果となる符号なし 64 ビットの値"
  },
  "戻り値": { "v": "元の符号付き 64 ビットの整数" },
  "副作用": {},
  "エラー": {},
  "補足": []
}
*/
inline std::int64_t ジグザグ復号(std::uint64_t u) {
    return zigzag_decode(u);
}

/*
{
  "責務": { "可変長整数符号化": "varint_encode の日本語の別名" },
  "処理": ["varint_encode(values) の結果を返す"],
  "引数": {
    "values": "符号化する符号なし 64 ビットの値の列"
  },
  "戻り値": { "bytes": "連結された LEB128 のバイト列" },
  "副作用": {},
  "エラー": {},
  "補足": []
}
*/
inline std::vector<std::uint8_t> 可変長整数符号化(const std::vector<std::uint64_t>& values) {
    return varint_encode(values);
}

/*
{
  "責務": { "可変長整数復号": "varint_decode の日本語の別名" },
  "処理": ["varint_decode(bytes, count) の結果を返す"],
  "引数": {
    "bytes": "LEB128 のバイト列",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "取り出した符号なし 64 ビットの値の列" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "varint_decode と同じ条件"
  },
  "補足": []
}
*/
inline std::vector<std::uint64_t> 可変長整数復号(const std::vector<std::uint8_t>& bytes, std::size_t count) {
    return varint_decode(bytes, count);
}

}  // namespace jp_zigzag_varint
