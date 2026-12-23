#ifndef OLJ_JP_LZ77_HPP
#define OLJ_JP_LZ77_HPP

#include <algorithm>
#include <cstddef>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace lz77 {

/*
{
  "責務": { "token": "LZ77の1つの符号語（距離・長さ・次の文字の3つ組）を保持する" },
  "フィールド": {
    "distance": "現在の位置から何バイト前の文字列を複写するか。0は複写なし",
    "length": "前の文字列から複写するバイト数。0は複写なし（文字だけを出力する）",
    "next": "複写の後に続けて出力する1バイトの文字"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "distance が 0 のとき length も 0 でなければならない。decompress で検査する",
    "複写元は重なってよい（length が distance より大きい場合も有効）"
  ]
}
*/
struct token {
    std::size_t distance = 0;
    std::size_t length = 0;
    char next = '\0';

    /*
    {
      "責務": { "operator==": "2つのトークンのフィールドがすべて等しいかを判定する" },
      "処理": ["distance を比較する", "length を比較する", "next を比較する"],
      "引数": { "other": "比較対象のトークン" },
      "戻り値": { "result": "3つのフィールドがすべて等しいとき true" },
      "副作用": {},
      "エラー": {},
      "補足": ["主にテストで使う"]
    }
    */
    bool operator==(const token& other) const {
        // 3つのフィールドをすべて比較する
        return distance == other.distance && length == other.length && next == other.next;
    }

    /*
    {
      "責務": { "operator!=": "2つのトークンが1つでも異なるかを判定する" },
      "処理": ["operator== の結果を反転する"],
      "引数": { "other": "比較対象のトークン" },
      "戻り値": { "result": "いずれかのフィールドが異なるとき true" },
      "副作用": {},
      "エラー": {},
      "補足": []
    }
    */
    bool operator!=(const token& other) const {
        // 等価判定の結果を反転する
        return !(*this == other);
    }
};

/*
{
  "責務": { "compress": "入力のバイト列を LZ77 の符号語の列に変換する" },
  "処理": [
    "window が 0 なら std::invalid_argument を投げる",
    "入力が空なら空の列を返す",
    "現在の位置から、窓の範囲内で最も長く一致する位置を線形に探す",
    "一致の長さは残りの入力より1つ少なくし、最後の1バイトを次の文字として残す",
    "符号語（距離, 長さ, 次の文字）を追加し、位置を長さ+1 だけ進める",
    "入力の末尾まで繰り返す"
  ],
  "引数": {
    "bytes": "圧縮する入力のバイト列（UTF-8 かどうかは問わない）",
    "window": "参照できる最大の距離。1 以上でなければならない。既定値は 4096"
  },
  "戻り値": { "tokens": "符号語の列。入力が空なら空の列" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "window が 0 のとき" },
  "補足": [
    "一致の探索は総当たりで、計算量は概ね 入力長 × window × 一致長",
    "一致しないときは distance=0, length=0 の符号語になる",
    "decompress(compress(x)) == x が成り立つ"
  ]
}
*/
std::vector<token> compress(std::string_view bytes, std::size_t window = 4096);

/*
{
  "責務": { "decompress": "符号語の列から元のバイト列を復元する" },
  "処理": [
    "出力用の文字列を空で用意する",
    "符号語ごとに、length が 0 なら distance も 0 であることを検査する",
    "length が 1 以上なら、distance が 1 以上かつ現在の出力長以下であることを検査する",
    "distance だけ前の文字を1バイトずつ出力末尾に複写する",
    "最後に next を出力末尾に追加する"
  ],
  "引数": { "tokens": "compress が作った符号語の列" },
  "戻り値": { "text": "復元したバイト列" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "length が 0 で distance が 0 以外、または length が 1 以上で distance が 0 もしくは現在の出力長より大きい"
  },
  "補足": [
    "窓の大きさは引数にないため、窓の上限は検査しない（現在の位置より前であることだけを検査する）",
    "検査に失敗した時点で例外を投げ、それまでの出力は呼び出し側に返さない"
  ]
}
*/
std::string decompress(const std::vector<token>& tokens);

}  // namespace lz77

namespace lz77 {

// 以下は上で宣言した関数の定義（ヘッダのみ。出典: Ziv & Lempel, 1977）
// 所有権は標準コンテナだけを使い、生ポインタと手動の確保・解放は使わない

// 窓内で最も長く一致する位置を探し、符号語を作って列に追加する
inline std::vector<token> compress(std::string_view bytes, std::size_t window) {
    // 窓の大きさは 1 以上でなければならない
    if (window == 0) {
        throw std::invalid_argument("lz77::compress: window は 1 以上である必要があります");
    }

    std::vector<token> result;
    const std::size_t n = bytes.size();
    std::size_t pos = 0;

    while (pos < n) {
        // 参照できる距離の上限は窓の大きさと現在の位置のうち小さい方
        const std::size_t max_dist = std::min(window, pos);
        // 最後の1バイトは次の文字として残すため、一致の長さは残りより1つ少なくする
        const std::size_t max_len = n - pos - 1;

        std::size_t best_len = 0;
        std::size_t best_dist = 0;

        for (std::size_t d = 1; d <= max_dist && best_len < max_len; ++d) {
            // 距離 d の位置から一致する長さを数える（重なる複写も入力に対して比べる）
            std::size_t len = 0;
            while (len < max_len && bytes[pos - d + len] == bytes[pos + len]) {
                ++len;
            }
            if (len > best_len) {
                best_len = len;
                best_dist = d;
            }
        }

        // 一致がなければ距離 0・長さ 0 の符号語になる
        token t;
        t.distance = best_dist;
        t.length = best_len;
        t.next = bytes[pos + best_len];
        result.push_back(t);

        // 一致した長さと次の文字の分だけ位置を進める
        pos += best_len + 1;
    }

    return result;
}

// 符号語を順に展開し、出力末尾から距離だけ前の文字を複写する
inline std::string decompress(const std::vector<token>& tokens) {
    std::string out;

    for (const token& t : tokens) {
        if (t.length == 0) {
            // 複写なしの符号語では距離も 0 でなければならない
            if (t.distance != 0) {
                throw std::invalid_argument("lz77::decompress: 長さ 0 の符号語の距離は 0 である必要があります");
            }
        } else {
            // 複写する符号語では、距離が 1 以上で現在の出力長以下でなければならない
            if (t.distance == 0 || t.distance > out.size()) {
                throw std::invalid_argument("lz77::decompress: 不正な距離です（現在の位置より前ではありません）");
            }
            // 重なる複写に対応するため、1バイトずつ出力末尾に追加する
            for (std::size_t i = 0; i < t.length; ++i) {
                // push_back の引数が出力自身を指さないよう、先に値を取り出す
                const char copied = out[out.size() - t.distance];
                out.push_back(copied);
            }
        }
        // 複写の後に次の文字を追加する
        out.push_back(t.next);
    }

    return out;
}

}  // namespace lz77

#endif  // OLJ_JP_LZ77_HPP
