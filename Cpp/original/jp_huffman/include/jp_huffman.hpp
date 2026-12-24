#ifndef OLJ_JP_HUFFMAN_HPP
#define OLJ_JP_HUFFMAN_HPP

#include <cstddef>
#include <functional>
#include <map>
#include <queue>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <utility>
#include <vector>

/*
{
  "責務": { "jp_huffman": "出現頻度から Huffman 符号を作り、UTF-8 文字列の符号化と復号を行う名前空間" },
  "補足": [
    "出典: Huffman (1952)。優先度付きキューによる木の構築",
    "文字の単位は UTF-8 のコードポイント"
  ]
}
*/
namespace jp_huffman {

namespace detail {

// 木のノードを示す無効な添字。
constexpr std::size_t npos = static_cast<std::size_t>(-1);

/*
{
  "責務": { "node": "Huffman 木の 1 ノード（葉または内部ノード）を保持する" },
  "フィールド": {
    "weight": "このノードの出現頻度の合計",
    "min_symbol": "このノードの部分木に含まれる最小のコードポイント（同頻度時の並び順に使う）",
    "is_leaf": "葉なら true",
    "symbol": "葉のコードポイント（内部ノードでは未使用）",
    "left": "0 の枝の子ノードの添字（無ければ npos）",
    "right": "1 の枝の子ノードの添字（無ければ npos）"
  },
  "補足": [
    "ノードは std::vector に格納し、添字で参照する。生ポインタは使わない"
  ]
}
*/
struct node {
    std::size_t weight;
    char32_t min_symbol;
    bool is_leaf;
    char32_t symbol;
    std::size_t left;
    std::size_t right;
};

/*
{
  "責務": { "decode_utf8": "UTF-8 文字列を検査しながらコードポイント列へ分解する" },
  "処理": [
    "先頭バイトから続くバイト数を決める",
    "続きのバイトが不足していないか、継続バイトの形式が正しいかを検査する",
    "過長表現・サロゲート・0x10FFFF 超えを拒否する",
    "コードポイントを順に配列へ追加する"
  ],
  "引数": { "text": "検査する UTF-8 文字列" },
  "戻り値": { "codepoints": "分解したコードポイントの配列（空文字なら空配列）" },
  "エラー": { "std::invalid_argument": "不正な UTF-8 のとき" },
  "補足": ["副作用は無く、引数は変更しない"]
}
*/
inline std::vector<char32_t> decode_utf8(std::string_view text) {
    std::vector<char32_t> out;
    std::size_t i = 0;
    while (i < text.size()) {
        // 先頭バイトから、この文字のバイト数と最小のコードポイントを決める
        const auto b0 = static_cast<unsigned char>(text[i]);
        std::size_t len = 0;
        char32_t min_cp = 0;
        char32_t cp = 0;
        if (b0 < 0x80) {
            len = 1;
            cp = b0;
        } else if (b0 >= 0xC2 && b0 <= 0xDF) {
            len = 2;
            min_cp = 0x80;
            cp = static_cast<char32_t>(b0 & 0x1F);
        } else if (b0 >= 0xE0 && b0 <= 0xEF) {
            len = 3;
            min_cp = 0x800;
            cp = static_cast<char32_t>(b0 & 0x0F);
        } else if (b0 >= 0xF0 && b0 <= 0xF4) {
            len = 4;
            min_cp = 0x10000;
            cp = static_cast<char32_t>(b0 & 0x07);
        } else {
            throw std::invalid_argument("不正な UTF-8 の先頭バイトです");
        }
        if (i + len > text.size()) {
            throw std::invalid_argument("UTF-8 の文字が途中で終わっています");
        }
        // 継続バイト（10xxxxxx）を取り込む
        for (std::size_t k = 1; k < len; ++k) {
            const auto b = static_cast<unsigned char>(text[i + k]);
            if ((b & 0xC0) != 0x80) {
                throw std::invalid_argument("UTF-8 の継続バイトが不正です");
            }
            cp = static_cast<char32_t>((cp << 6) | (b & 0x3F));
        }
        // 過長表現・サロゲート・Unicode の上限を拒否する
        if (cp < min_cp || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
            throw std::invalid_argument("不正な UTF-8 のコードポイントです");
        }
        out.push_back(cp);
        i += len;
    }
    return out;
}

/*
{
  "責務": { "append_utf8": "コードポイント 1 つを UTF-8 の byte 列にして文字列へ追加する" },
  "処理": [
    "コードポイントの大きさから必要なバイト数を決める",
    "先頭バイトと継続バイトを順に追加する"
  ],
  "引数": {
    "out": "追加先の文字列（変更される）",
    "cp": "追加するコードポイント（0 から 0x10FFFF の有効な値であること）"
  },
  "戻り値": {},
  "副作用": { "out": "UTF-8 の byte 列が末尾に追加される" },
  "補足": ["呼び出し側が decode_utf8 と同じ範囲の値だけを渡すこと"]
}
*/
inline void append_utf8(std::string& out, char32_t cp) {
    if (cp < 0x80) {
        out.push_back(static_cast<char>(cp));
    } else if (cp < 0x800) {
        out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    } else if (cp < 0x10000) {
        out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    } else {
        out.push_back(static_cast<char>(0xF0 | (cp >> 18)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 12) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    }
}

}  // namespace detail

/*
{
  "責務": { "huffman_code": "文字ごとの Huffman 符号表を保持し、符号化と復号を行う" },
  "フィールド": {
    "nodes_": "Huffman 木のノード列（添字で参照する）",
    "root_": "木の根の添字（符号表が空のときは npos）",
    "codes_": "コードポイントから符号（bit 列）への対応表"
  },
  "処理": [
    "build で文字の出現頻度を数え、優先度付きキューで木を作る",
    "木を辿って各文字の符号を決め、符号表に保存する",
    "encode は文字ごとに符号を連結する",
    "decode は木を根から辿り、葉に着くたびに文字を出力する"
  ],
  "補足": [
    "出現頻度が同じ場合は、部分木の最小コードポイントで順序を決めるため、同じ入力からは常に同じ符号表ができる",
    "1 種類の文字だけの入力では、その文字に 1 ビットの符号（0）を割り当てる",
    "所有権は標準コンテナだけを使い、生ポインタは使わない",
    "コピーと移動は標準コンテナの既定の動作に従う"
  ]
}
*/
class huffman_code {
public:
    /*
    {
      "責務": { "build": "文字列の出現頻度から符号表を作る" },
      "処理": [
        "UTF-8 として検査し、コードポイント列へ分解する",
        "コードポイントごとの出現頻度を数える",
        "頻度の小さい 2 つのノードを優先度付きキューから取り出して親ノードを作る（同頻度は最小コードポイントで順序を決める）",
        "木の根から葉まで辿って各文字の符号を決め、符号表に保存する"
      ],
      "引数": { "text": "符号表の元になる UTF-8 文字列（空文字可）" },
      "戻り値": { "code": "作成した符号表。空文字なら符号表は空" },
      "エラー": { "std::invalid_argument": "text が不正な UTF-8 のとき" },
      "補足": [
        "1 種類の文字だけのときは、その文字に 1 ビットの符号（0）を割り当てる",
        "木を辿る処理は反復で行い、再帰は使わない"
      ]
    }
    */
    static huffman_code build(std::string_view text) {
        huffman_code result;
        const std::vector<char32_t> symbols = detail::decode_utf8(text);
        if (symbols.empty()) {
            // 空文字は空の符号表を返す
            return result;
        }

        // コードポイントごとの出現頻度を、コードポイント順に数える
        std::map<char32_t, std::size_t> freq;
        for (char32_t cp : symbols) {
            ++freq[cp];
        }

        // キーは (頻度, 最小コードポイント, ノード添字)。小さい順に取り出す
        using key = std::tuple<std::size_t, char32_t, std::size_t>;
        std::priority_queue<key, std::vector<key>, std::greater<key>> queue;
        for (const auto& entry : freq) {
            result.nodes_.push_back(detail::node{entry.second, entry.first, true, entry.first, detail::npos, detail::npos});
            queue.emplace(entry.second, entry.first, result.nodes_.size() - 1);
        }

        // 最も頻度の小さい 2 つを結合する
        while (queue.size() > 1) {
            const key a = queue.top();
            queue.pop();
            const key b = queue.top();
            queue.pop();
            const std::size_t weight = std::get<0>(a) + std::get<0>(b);
            const char32_t min_symbol = std::get<1>(a) < std::get<1>(b) ? std::get<1>(a) : std::get<1>(b);
            // 小さい方を 0 の枝、大きい方を 1 の枝にする
            result.nodes_.push_back(detail::node{weight, min_symbol, false, 0, std::get<2>(a), std::get<2>(b)});
            queue.emplace(weight, min_symbol, result.nodes_.size() - 1);
        }

        std::size_t top_index = std::get<2>(queue.top());
        if (result.nodes_.size() == 1) {
            // 1 種類の文字だけのときは、葉を 0 の枝に持つ根を追加して符号 0 を与える
            const detail::node leaf = result.nodes_[0];
            result.nodes_.push_back(detail::node{leaf.weight, leaf.min_symbol, false, 0, 0, detail::npos});
            top_index = result.nodes_.size() - 1;
        }
        result.root_ = top_index;

        // 根から葉へ、反復で符号を割り当てる
        std::vector<std::pair<std::size_t, std::vector<bool>>> stack;
        stack.emplace_back(result.root_, std::vector<bool>{});
        while (!stack.empty()) {
            std::pair<std::size_t, std::vector<bool>> item = std::move(stack.back());
            stack.pop_back();
            const std::size_t index = item.first;
            const detail::node current = result.nodes_[index];
            if (current.is_leaf) {
                result.codes_[current.symbol] = std::move(item.second);
                continue;
            }
            if (current.left != detail::npos) {
                std::vector<bool> left_prefix = item.second;
                left_prefix.push_back(false);
                stack.emplace_back(current.left, std::move(left_prefix));
            }
            if (current.right != detail::npos) {
                std::vector<bool> right_prefix = std::move(item.second);
                right_prefix.push_back(true);
                stack.emplace_back(current.right, std::move(right_prefix));
            }
        }
        return result;
    }

    /*
    {
      "責務": { "encode": "UTF-8 文字列を符号表で bit 列に変換する" },
      "処理": [
        "text を UTF-8 として検査し、コードポイント列へ分解する",
        "各コードポイントの符号を符号表から探す",
        "符号を順に連結して返す"
      ],
      "引数": { "text": "符号化する UTF-8 文字列（空文字可）" },
      "戻り値": { "bits": "符号化した bit 列。空文字なら空の列" },
      "エラー": {
        "std::invalid_argument": "text が不正な UTF-8 のとき、または符号表にない文字を含むとき"
      },
      "補足": ["符号表が空の場合、空文字以外は符号表にない文字として扱う"]
    }
    */
    std::vector<bool> encode(std::string_view text) const {
        std::vector<bool> bits;
        for (char32_t cp : detail::decode_utf8(text)) {
            const auto it = codes_.find(cp);
            if (it == codes_.end()) {
                throw std::invalid_argument("符号表にない文字を符号化できません");
            }
            bits.insert(bits.end(), it->second.begin(), it->second.end());
        }
        return bits;
    }

    /*
    {
      "責務": { "decode": "bit 列を符号表で UTF-8 文字列に戻す" },
      "処理": [
        "空の bit 列なら空文字を返す",
        "木の根から、bit ごとに 0 なら左、1 なら右へ進む",
        "葉に着いたら、その文字を UTF-8 で出力し、根へ戻る",
        "最後まで読んでも根に戻らなければエラーにする"
      ],
      "引数": { "bits": "復号する bit 列（符号化の結果）" },
      "戻り値": { "text": "復号した UTF-8 文字列" },
      "エラー": {
        "std::invalid_argument": "符号表が空なのに bit 列があるとき、対応しない bit があるとき、bit 列が途中で終わっているとき"
      },
      "補足": ["bits は変更しない。符号表は変更しない"]
    }
    */
    std::string decode(const std::vector<bool>& bits) const {
        std::string out;
        if (bits.empty()) {
            return out;
        }
        if (root_ == detail::npos) {
            throw std::invalid_argument("符号表が空のため復号できません");
        }
        std::size_t current = root_;
        for (bool bit : bits) {
            const detail::node& n = nodes_[current];
            const std::size_t next = bit ? n.right : n.left;
            if (next == detail::npos) {
                throw std::invalid_argument("符号に対応しない bit 列です");
            }
            if (nodes_[next].is_leaf) {
                // 葉に着いたら文字を出力し、次の符号のために根へ戻る
                detail::append_utf8(out, nodes_[next].symbol);
                current = root_;
            } else {
                current = next;
            }
        }
        if (current != root_) {
            throw std::invalid_argument("bit 列が途中で終わっています");
        }
        return out;
    }

private:
    // Huffman 木のノード列。添字で参照する
    std::vector<detail::node> nodes_;
    // 木の根の添字。符号表が空のときは npos
    std::size_t root_ = detail::npos;
    // コードポイントから符号への対応表
    std::map<char32_t, std::vector<bool>> codes_;
};

}  // namespace jp_huffman

#endif  // OLJ_JP_HUFFMAN_HPP
