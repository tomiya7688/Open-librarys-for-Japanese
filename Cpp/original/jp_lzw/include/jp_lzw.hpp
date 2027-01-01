#ifndef JP_LZW_HPP
#define JP_LZW_HPP

#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>

namespace jp_lzw {

// 辞書の上限の語数（符号は 0 から 4095 まで）
inline constexpr std::size_t kMaxDictionarySize = 4096;

// 初期辞書に入る 1 バイトの語の数（符号 0 から 255）
inline constexpr std::size_t kInitialDictionarySize = 256;

/*
{
  "責務": { "lzw_encode": "バイト列を LZW の符号（整数）の列へ変換する" },
  "処理": [
    "入力が空なら空の符号列を返す",
    "現在の語 w を、先頭のバイトの符号（0 から 255）で始める",
    "次のバイト c を読み、w と c を連結した語が辞書にあれば w をその符号にして次へ進む",
    "無ければ w の符号を出力し、辞書が上限未満なら wc を 256 以降の符号で登録する",
    "登録の後、w を c の 1 バイトの符号にして次へ進む",
    "入力の終わりに、残った w の符号を出力する"
  ],
  "引数": {
    "data": "符号化するバイト列（std::string_view）"
  },
  "戻り値": {
    "codes": "符号（std::uint16_t）の列。値は 0 から 4095 まで"
  },
  "副作用": {},
  "例外": {},
  "補足": [
    "辞書の上限に達したら新しい語を登録せず、リセットもしない",
    "辞書の検索には、（前の語の符号 × 256 + バイト）を鍵にした連想配列を使う"
  ]
}
*/
inline std::vector<std::uint16_t> lzw_encode(std::string_view data) {
    std::vector<std::uint16_t> codes;
    if (data.empty()) {
        return codes;
    }

    // 登録済みの語の表。鍵は（語の符号 × 256 + 次のバイト）、値は登録された符号
    std::unordered_map<std::uint32_t, std::uint16_t> table;
    // 次に登録する符号の値
    std::size_t next_code = kInitialDictionarySize;
    // 現在の語の符号。最初は 1 バイトの語
    std::uint32_t w = static_cast<unsigned char>(data[0]);

    for (std::size_t i = 1; i < data.size(); ++i) {
        const std::uint32_t c = static_cast<unsigned char>(data[i]);
        const std::uint32_t key = (w << 8) | c;

        // wc が辞書にあれば、語を伸ばして次へ進む
        const auto found = table.find(key);
        if (found != table.end()) {
            w = found->second;
            continue;
        }

        // wc が無ければ w の符号を出し、上限未満なら wc を登録する
        codes.push_back(static_cast<std::uint16_t>(w));
        if (next_code < kMaxDictionarySize) {
            table.emplace(key, static_cast<std::uint16_t>(next_code));
            ++next_code;
        }
        w = c;
    }

    // 入力の終わりに残った語の符号を出す
    codes.push_back(static_cast<std::uint16_t>(w));
    return codes;
}

/*
{
  "責務": { "lzw_decode": "LZW の符号の列を元のバイト列へ戻す" },
  "処理": [
    "符号列が空なら空の文字列を返す",
    "初期辞書（0 から 255 の 1 バイトの語）を作る",
    "先頭の符号が初期辞書に無ければ例外を投げる",
    "先頭の符号の語を出力し、前の語とする",
    "以降の符号ごとに、辞書にあればその語を、次の符号と同じ値（KwKwK の特例）なら前の語と前の語の先頭バイトの連結を語とする",
    "どちらでもなければ例外を投げる",
    "語を出力し、辞書が上限未満なら前の語と今の語の先頭バイトの連結を登録する",
    "今の語を前の語として次へ進む"
  ],
  "引数": {
    "codes": "符号（std::uint16_t）の列"
  },
  "戻り値": {
    "data": "復元した元のバイト列（std::string）"
  },
  "副作用": {},
  "例外": {
    "std::invalid_argument": "辞書に無い符号が含まれるとき"
  },
  "補足": [
    "符号化と同じ上限（4096 語）で辞書を管理し、上限に達したら登録しない",
    "辞書の大きさ以上で、かつ登録されるはずの値と一致しない符号は不正として扱う"
  ]
}
*/
inline std::string lzw_decode(const std::vector<std::uint16_t>& codes) {
    std::string out;
    if (codes.empty()) {
        return out;
    }

    // 辞書。添字が符号の値に対応する
    std::vector<std::string> dict;
    dict.reserve(kMaxDictionarySize);
    for (std::size_t b = 0; b < kInitialDictionarySize; ++b) {
        dict.push_back(std::string(1, static_cast<char>(b)));
    }

    // 先頭の符号は初期辞書の範囲でなければならない
    const std::size_t first = codes[0];
    if (first >= dict.size()) {
        throw std::invalid_argument("jp_lzw: 辞書に無い符号が含まれています");
    }
    // 前の語（最初は先頭の符号の語）
    std::string prev = dict[first];
    out = prev;

    for (std::size_t i = 1; i < codes.size(); ++i) {
        const std::size_t code = codes[i];
        std::string entry;

        if (code < dict.size()) {
            // 辞書に既にある語
            entry = dict[code];
        } else if (code == dict.size() && dict.size() < kMaxDictionarySize) {
            // まだ登録されていない語（KwKwK の特例）。前の語の先頭バイトを足す
            entry = prev + prev[0];
        } else {
            throw std::invalid_argument("jp_lzw: 辞書に無い符号が含まれています");
        }

        out += entry;

        // 上限未満なら、前の語と今の語の先頭バイトを連結して登録する
        if (dict.size() < kMaxDictionarySize) {
            dict.push_back(prev + entry[0]);
        }
        prev = std::move(entry);
    }
    return out;
}

/*
{
  "責務": { "LZW符号化": "lzw_encode の日本語の別名として、バイト列を符号の列にする" },
  "処理": [
    "lzw_encode へそのまま処理を渡し、結果を返す"
  ],
  "引数": {
    "data": "符号化するバイト列（std::string_view）"
  },
  "戻り値": {
    "codes": "符号（std::uint16_t）の列"
  },
  "副作用": {},
  "例外": {},
  "補足": ["UTF-8 の識別子による別名。内容は lzw_encode と同じ"]
}
*/
inline std::vector<std::uint16_t> LZW符号化(std::string_view data) {
    return lzw_encode(data);
}

/*
{
  "責務": { "LZW復号": "lzw_decode の日本語の別名として、符号の列を元のバイト列へ戻す" },
  "処理": [
    "lzw_decode へそのまま処理を渡し、結果を返す"
  ],
  "引数": {
    "codes": "符号（std::uint16_t）の列"
  },
  "戻り値": {
    "data": "復元した元のバイト列（std::string）"
  },
  "副作用": {},
  "例外": {
    "std::invalid_argument": "辞書に無い符号が含まれるとき"
  },
  "補足": ["UTF-8 の識別子による別名。内容は lzw_decode と同じ"]
}
*/
inline std::string LZW復号(const std::vector<std::uint16_t>& codes) {
    return lzw_decode(codes);
}

}  // namespace jp_lzw

#endif  // JP_LZW_HPP
