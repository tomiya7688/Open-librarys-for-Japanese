#pragma once

#include <string>
#include <string_view>

namespace jp_json_escape {

namespace detail {

/*
{
  "責務": { "append_escaped_char": "1 バイトを JSON 文字列の中での書き方に変えて、出力文字列の末尾に追加する" },
  "処理": [
    "引用符・円記号・制御文字の書き方を switch で選ぶ",
    "改行などの短い書き方が無い 0x00〜0x1F は、小文字の 16 進 2 桁で \\u00XX の形にする",
    "それ以外（0x7F や 0x80 以上のバイトを含む）は、そのまま追加する"
  ],
  "引数": {
    "out": "変換結果を追加する出力文字列（呼び出し元が所有する）",
    "byte": "変換する 1 バイト（符号なしとして扱う）"
  },
  "戻り値": [],
  "副作用": { "out": "末尾に変換後の文字列を追加する" },
  "エラー": {},
  "補足": [
    "UTF-8 の検査は行わない。0x80 以上のバイトは 1 バイトずつそのまま追加する",
    "呼び出し側が char を渡す時は、符号あり char の負の値を避けるため unsigned char にキャストしてから渡す"
  ]
}
*/
inline void append_escaped_char(std::string& out, unsigned char byte) {
    // 16 進の桁（小文字）
    static constexpr char kHexDigits[] = "0123456789abcdef";

    switch (byte) {
        case '"':
            out += "\\\"";
            return;
        case '\\':
            out += "\\\\";
            return;
        case '\n':
            out += "\\n";
            return;
        case '\r':
            out += "\\r";
            return;
        case '\t':
            out += "\\t";
            return;
        case '\b':
            out += "\\b";
            return;
        case '\f':
            out += "\\f";
            return;
        default:
            break;
    }

    // 短い書き方が無い制御文字は \u00XX の形にする
    if (byte < 0x20) {
        out += "\\u00";
        out.push_back(kHexDigits[byte >> 4]);
        out.push_back(kHexDigits[byte & 0x0F]);
        return;
    }

    // 通常の文字（日本語の UTF-8 バイトや 0x7F を含む）はそのまま残す
    out.push_back(static_cast<char>(byte));
}

}  // namespace detail

/*
{
  "責務": { "escape_json_string": "文字列を JSON の文字列の中身の形にエスケープして返す（前後の引用符は付けない）" },
  "処理": [
    "出力用の空の文字列を用意し、入力の長さ分の容量を確保する",
    "text を先頭から 1 バイトずつ見て、append_escaped_char で変換して追加する",
    "変換後の文字列を返す"
  ],
  "引数": {
    "text": "エスケープする文字列（UTF-8 を想定するが検査しない）"
  },
  "戻り値": {
    "escaped": "エスケープ後の文字列。入力が空なら空文字列"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "text の範囲内だけを読む。終端の NUL 文字は探さない",
    "不正な UTF-8 もそのままのバイトとして残す",
    "日本語などの多バイト文字は \\u の形に変えず、そのまま残す"
  ]
}
*/
inline std::string escape_json_string(std::string_view text) {
    // エスケープ後の文字列
    std::string out;
    out.reserve(text.size());

    // 1 バイトずつ変換して追加する（範囲は text の長さまで）
    for (const char ch : text) {
        detail::append_escaped_char(out, static_cast<unsigned char>(ch));
    }
    return out;
}

/*
{
  "責務": { "quote_json_string": "文字列をエスケープし、前後を引用符で囲んだ JSON の文字列の形にして返す" },
  "処理": [
    "先頭に引用符 1 つを入れる",
    "escape_json_string で text をエスケープして追加する",
    "末尾に引用符 1 つを追加して返す"
  ],
  "引数": {
    "text": "引用符で囲んでエスケープする文字列（UTF-8 を想定するが検査しない）"
  },
  "戻り値": {
    "quoted": "前後に引用符を付けたエスケープ後の文字列。入力が空なら 2 文字の引用符だけの文字列"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["エスケープの規則は escape_json_string と同じ"]
}
*/
inline std::string quote_json_string(std::string_view text) {
    // 先頭の引用符
    std::string out = "\"";
    // エスケープした本文を追加する
    out += escape_json_string(text);
    // 末尾の引用符
    out += "\"";
    return out;
}

}  // namespace jp_json_escape
