#pragma once

#include <algorithm>
#include <cstddef>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace jp_lz78 {

/*
{
  "責務": { "Code": "LZ78 の符号。(辞書番号, 文字) の組" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "first は親の語句の辞書番号（0 は空の語句）",
    "second は親の語句の直後に続く 1 バイト"
  ]
}
*/
using Code = std::pair<std::size_t, char>;

/*
{
  "責務": { "lz78_encode": "バイト列を LZ78 の (辞書番号, 文字) の列へ符号化する" },
  "処理": [
    "辞書を空にし、現在の語句の番号を 0（空の語句）にする",
    "1 バイトずつ読み、(現在の番号, そのバイト) が辞書にあれば、現在の番号をその値にする",
    "辞書になければ (現在の番号, そのバイト) を符号として出力し、新しい語句を辞書へ登録する",
    "現在の番号を 0 に戻して次へ進む",
    "入力の終わりに現在の番号 w が 0 でなければ、w の親の番号と w の最後の文字の組を符号として出力する（標準の LZ78 に合わせた末尾規則）"
  ],
  "引数": {
    "text": "符号化するバイト列（std::string_view。文字単位ではなくバイト単位で扱う）"
  },
  "戻り値": {
    "codes": "(辞書番号, 文字) の組の列。空文字列なら空"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "辞書の番号は 1 から順に振る。番号 0 は空の語句を表す",
    "末尾の未確定の語句 w は、(w の親の番号, w の最後の文字) の符号で表すため、復号結果は元の列と完全に一致する",
    "例: \"aa\" は (0,'a'), (0,'a') になる。w が 1 文字なら親の番号は 0",
    "辞書は std::map で持つ。計算量は O(n log n)"
  ]
}
*/
inline std::vector<Code> lz78_encode(std::string_view text) {
    std::vector<Code> codes;
    // (親の語句の番号, 文字) から、その語句の番号への対応。番号 0 は空の語句
    std::map<std::pair<std::size_t, char>, std::size_t> dict;
    // 番号 k の語句の (親の番号, 最後の文字)。entries[k - 1] に入れる（番号 0 は空の語句なので保持しない）
    std::vector<Code> entries;
    // 現在読んでいる語句の辞書番号（0 は空の語句）
    std::size_t current = 0;
    for (char c : text) {
        const auto found = dict.find(std::make_pair(current, c));
        if (found != dict.end()) {
            // 辞書にあれば語句を 1 バイト伸ばして次へ進む
            current = found->second;
            continue;
        }
        // 辞書になければ符号を出し、新しい語句を次の番号で登録する
        codes.emplace_back(current, c);
        entries.emplace_back(current, c);
        dict.emplace(std::make_pair(current, c), entries.size());
        current = 0;
    }
    // 入力の終わりの未確定の語句 w（番号 current）は、(w の親の番号, w の最後の文字) の符号で出力する
    if (current != 0) {
        codes.push_back(entries[current - 1]);
    }
    return codes;
}

/*
{
  "責務": { "lz78_decode": "LZ78 の (辞書番号, 文字) の列から元のバイト列を復元する" },
  "処理": [
    "i 番目の符号の辞書番号が、既に使える範囲（0 から i まで）か確かめる",
    "範囲外なら std::invalid_argument を投げる",
    "辞書番号を親へたどって語句を組み立て、末尾に文字を足して出力する",
    "(辞書番号, 文字) を次の番号の語句として登録する"
  ],
  "引数": {
    "codes": "符号化で得た (辞書番号, 文字) の組の列"
  },
  "戻り値": {
    "text": "復元したバイト列。空の列なら空文字列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "符号の辞書番号が、その時点で使える範囲を超えている"
  },
  "補足": [
    "i 番目の符号の時点で使える番号は 0 から i まで",
    "計算量は出力の大きさに比例する"
  ]
}
*/
inline std::string lz78_decode(const std::vector<Code>& codes) {
    // 番号 k の語句の (親の番号, 文字)。entries[k - 1] に入れる（番号 0 は空の語句なので保持しない）
    std::vector<Code> entries;
    entries.reserve(codes.size());
    std::string out;
    for (std::size_t i = 0; i < codes.size(); ++i) {
        const std::size_t parent = codes[i].first;
        const char ch = codes[i].second;
        // i 番目の時点で登録されている番号は 0 から i まで
        if (parent > i) {
            throw std::invalid_argument("jp_lz78: 辞書番号が範囲外です");
        }
        // 親の語句を、親から根へたどって逆順に集める
        std::string phrase;
        for (std::size_t index = parent; index != 0; index = entries[index - 1].first) {
            phrase.push_back(entries[index - 1].second);
        }
        // 集めた文字を正しい順に戻し、続く文字を付けて出力する
        out.append(phrase.rbegin(), phrase.rend());
        out.push_back(ch);
        // この符号が表す語句を、次の番号で登録する
        entries.emplace_back(parent, ch);
    }
    return out;
}

/*
{
  "責務": { "符号化": "lz78_encode の日本語の別名" },
  "処理": ["lz78_encode にそのまま委譲する"],
  "引数": {
    "text": "符号化するバイト列"
  },
  "戻り値": {
    "codes": "(辞書番号, 文字) の組の列"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::vector<Code> 符号化(std::string_view text) {
    return lz78_encode(text);
}

/*
{
  "責務": { "復号": "lz78_decode の日本語の別名" },
  "処理": ["lz78_decode にそのまま委譲する"],
  "引数": {
    "codes": "(辞書番号, 文字) の組の列"
  },
  "戻り値": {
    "text": "復元したバイト列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "符号の辞書番号が範囲外"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::string 復号(const std::vector<Code>& codes) {
    return lz78_decode(codes);
}

}  // namespace jp_lz78
