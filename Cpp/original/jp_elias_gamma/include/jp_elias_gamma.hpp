#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace jp_elias_gamma {

namespace detail {

/*
{
  "責務": { "bit_width": "値を二進表記したときの桁数（先頭の 1 を含む）を求める" },
  "処理": [
    "値を 1 ビットずつ右へずらし、0 になるまでの回数を数える"
  ],
  "引数": {
    "value": "桁数を求める値"
  },
  "戻り値": { "width": "value の二進表記の桁数。value が 0 のときは 0" },
  "副作用": {},
  "エラー": {},
  "補足": ["0 は符号化できないため、呼び出し側で 0 を事前に除外する"]
}
*/
inline std::size_t bit_width(std::uint64_t value) {
    std::size_t width = 0;
    while (value != 0) {
        value >>= 1U;
        ++width;
    }
    return width;
}

/*
{
  "責務": { "BitWriter": "ビットを各バイトの上位ビットから順に詰めて、バイト列を作る" },
  "処理": [
    "書き込み位置が 8 の倍数になったら、新しい 0 のバイトを末尾へ足す",
    "ビットが 1 のときだけ、対応する位置のビットを立てる"
  ],
  "引数": {},
  "戻り値": {},
  "フィールド": {
    "bytes_": "詰めたバイト列。末尾の余りのビットは 0 のまま",
    "bit_count_": "これまでに書いたビットの総数"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["内部だけで使う。公開 API は gamma_encode を使う"]
}
*/
class BitWriter {
public:
    /*
    {
      "責務": { "put_bit": "1 ビットを末尾へ書き足す" },
      "処理": [
        "現在のバイトが埋まっていれば、新しい 0 のバイトを足す",
        "bit が true なら、そのバイトの対応する位置を 1 にする",
        "書き込んだビットの総数を 1 増やす"
      ],
      "引数": {
        "bit": "書き込む値。true は 1、false は 0"
      },
      "戻り値": [],
      "副作用": { "bytes_": "バイト列の末尾を更新する" },
      "エラー": {},
      "補足": []
    }
    */
    void put_bit(bool bit) {
        // 現在のバイト内での位置（0 が上位ビット）
        const std::size_t offset = bit_count_ % 8U;
        if (offset == 0) {
            bytes_.push_back(0);
        }
        if (bit) {
            bytes_.back() = static_cast<std::uint8_t>(bytes_.back() | (0x80U >> offset));
        }
        ++bit_count_;
    }

    /*
    {
      "責務": { "bytes": "これまでに詰めたバイト列を返す" },
      "処理": [
        "内部のバイト列の複製を返す"
      ],
      "引数": {},
      "戻り値": { "bytes": "末尾の余りを 0 で埋めたバイト列" },
      "副作用": {},
      "エラー": {},
      "補足": []
    }
    */
    std::vector<std::uint8_t> bytes() const {
        return bytes_;
    }

private:
    // 詰めたバイト列
    std::vector<std::uint8_t> bytes_;
    // 書き込んだビットの総数
    std::size_t bit_count_ = 0;
};

/*
{
  "責務": { "BitReader": "バイト列を上位ビットから順に 1 ビットずつ読む" },
  "処理": [
    "読み位置がバイト列の総ビット数に達していれば、例外を投げる",
    "読み位置のビットを上位から取り出し、位置を 1 進める"
  ],
  "引数": {},
  "戻り値": {},
  "フィールド": {
    "bytes_": "読み取る元のバイト列への参照",
    "bit_pos_": "次に読むビットの位置（先頭から数える）"
  },
  "副作用": {},
  "エラー": { "std::invalid_argument": "bytes が足りないのに読もうとしたとき" },
  "補足": ["元のバイト列は変更しない"]
}
*/
class BitReader {
public:
    /*
    {
      "責務": { "BitReader（コンストラクタ）": "読み取る元のバイト列を覚える" },
      "処理": [
        "バイト列への参照を保持し、読み位置を 0 にする"
      ],
      "引数": {
        "bytes": "読み取るバイト列。呼び出し側が寿命を保つ"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": {},
      "補足": []
    }
    */
    explicit BitReader(const std::vector<std::uint8_t>& bytes) : bytes_(bytes) {}

    /*
    {
      "責務": { "get_bit": "次の 1 ビットを読み、読み位置を 1 進める" },
      "処理": [
        "読み位置がバイト列の総ビット数以上なら、bytes が足りないとして例外を投げる",
        "読み位置のバイトから、上位からの対応するビットを取り出す"
      ],
      "引数": {},
      "戻り値": { "bit": "読んだビット。1 なら true、0 なら false" },
      "副作用": { "bit_pos_": "読み位置を 1 増やす" },
      "エラー": { "std::invalid_argument": "bytes の末尾を超えて読もうとしたとき" },
      "補足": []
    }
    */
    bool get_bit() {
        if (bit_pos_ >= bytes_.size() * 8U) {
            throw std::invalid_argument("bytes が足りないため、ガンマ符号を読めません");
        }
        // 読み位置のバイトの中で、上位から数えた位置
        const std::size_t offset = bit_pos_ % 8U;
        const bool bit = ((bytes_[bit_pos_ / 8U] >> (7U - offset)) & 1U) != 0;
        ++bit_pos_;
        return bit;
    }

private:
    // 読み取る元のバイト列
    const std::vector<std::uint8_t>& bytes_;
    // 次に読むビットの位置
    std::size_t bit_pos_ = 0;
};

}  // namespace detail

/*
{
  "責務": { "gamma_encode": "正の整数の列を Elias γ 符号で符号化し、ビットを詰めたバイト列を返す" },
  "処理": [
    "各値について 0 なら std::invalid_argument を投げる",
    "値の二進表記の先頭の 1 を除いたビット数 n だけ 0 を書く",
    "続けて値の二進表記（先頭の 1 を含む n + 1 ビット）を上位から書く",
    "全体の末尾の余りのビットは 0 で埋める"
  ],
  "引数": {
    "values": "符号化する値の列。各値は 1 以上"
  },
  "戻り値": { "bytes": "符号を各バイトの上位ビットから詰めたバイト列。values が空なら空" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "値に 0 が含まれるとき" },
  "補足": [
    "例: 1 → 1、2 → 010、3 → 011、4 → 00100"
  ]
}
*/
inline std::vector<std::uint8_t> gamma_encode(const std::vector<std::uint64_t>& values) {
    detail::BitWriter writer;
    for (std::uint64_t value : values) {
        if (value == 0) {
            throw std::invalid_argument("ガンマ符号は 1 以上の値だけを扱えます（0 は不可）");
        }
        // 二進表記の桁数（先頭の 1 を含む）
        const std::size_t width = detail::bit_width(value);
        // 長さ部: 先頭の 1 を除いたビット数 n（= width - 1）だけ 0 を書く
        for (std::size_t i = 1; i < width; ++i) {
            writer.put_bit(false);
        }
        // 値の二進表記を上位ビットから書く（先頭の 1 を含む）
        for (std::size_t i = width; i > 0; --i) {
            writer.put_bit(((value >> (i - 1U)) & 1U) != 0);
        }
    }
    return writer.bytes();
}

/*
{
  "責務": { "gamma_decode": "バイト列から Elias γ 符号を count 個読み取り、値の列を返す" },
  "処理": [
    "先頭から 0 を数え、最初の 1 が出るまでの 0 の個数 n を求める",
    "n が 64 以上なら値が 64 ビットを超えるため例外を投げる",
    "1 の直後の n ビットを続けて読み、先頭の 1 と合わせて値を組み立てる",
    "これを count 回繰り返す。末尾の余りのビットは無視する"
  ],
  "引数": {
    "bytes": "ガンマ符号を詰めたバイト列",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "復号した値の列（count 個）。count が 0 なら空" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "bytes が途中で足りないとき、または 64 ビットを超える符号だったとき"
  },
  "補足": [
    "bytes は符号として正しいものを前提とする。壊れた符号は例外になるか、別の値になる"
  ]
}
*/
inline std::vector<std::uint64_t> gamma_decode(const std::vector<std::uint8_t>& bytes, std::size_t count) {
    detail::BitReader reader(bytes);
    std::vector<std::uint64_t> values;
    // 1 個の値は少なくとも 1 ビットなので、確保量は bytes のビット数までに抑える
    values.reserve(std::min(count, bytes.size() * 8U));
    for (std::size_t k = 0; k < count; ++k) {
        // 長さ部: 最初の 1 が出るまでの 0 の個数 n
        std::size_t zeros = 0;
        while (!reader.get_bit()) {
            ++zeros;
            if (zeros >= 64) {
                throw std::invalid_argument("ガンマ符号の長さ部が 64 ビットを超えています");
            }
        }
        // 先頭の 1 を読んだ後に、続く n ビットを上位から組み立てる
        std::uint64_t value = 1;
        for (std::size_t i = 0; i < zeros; ++i) {
            value = (value << 1U) | (reader.get_bit() ? 1U : 0U);
        }
        values.push_back(value);
    }
    return values;
}

/*
{
  "責務": { "ガンマ符号化": "gamma_encode と同じ処理を、日本語の名前で呼べるようにする" },
  "処理": [
    "gamma_encode(values) をそのまま返す"
  ],
  "引数": {
    "values": "符号化する値の列。各値は 1 以上"
  },
  "戻り値": { "bytes": "gamma_encode の戻り値と同じバイト列" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "値に 0 が含まれるとき" },
  "補足": ["日本語の別名。同名の inline 関数で、処理は gamma_encode と同じ"]
}
*/
inline std::vector<std::uint8_t> ガンマ符号化(const std::vector<std::uint64_t>& values) {
    return gamma_encode(values);
}

/*
{
  "責務": { "ガンマ復号": "gamma_decode と同じ処理を、日本語の名前で呼べるようにする" },
  "処理": [
    "gamma_decode(bytes, count) をそのまま返す"
  ],
  "引数": {
    "bytes": "ガンマ符号を詰めたバイト列",
    "count": "取り出す値の個数"
  },
  "戻り値": { "values": "gamma_decode の戻り値と同じ値の列" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "bytes が途中で足りないとき、または 64 ビットを超える符号だったとき"
  },
  "補足": ["日本語の別名。同名の inline 関数で、処理は gamma_decode と同じ"]
}
*/
inline std::vector<std::uint64_t> ガンマ復号(const std::vector<std::uint8_t>& bytes, std::size_t count) {
    return gamma_decode(bytes, count);
}

}  // namespace jp_elias_gamma
