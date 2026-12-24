#ifndef JP_AHO_CORASICK_HPP
#define JP_AHO_CORASICK_HPP

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace jp_aho_corasick {

/*
{
  "責務": "一致 1 件（開始位置とパターン番号）を表す",
  "フィールド": {
    "start": "一致の開始位置（コードポイント単位、0 始まり）",
    "pattern": "パターンの番号（automaton に渡した順の 0 始まり）"
  },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "同じ内容のパターンを複数渡すと、それぞれ別の番号で一致します"
  ]
}
*/
struct match {
  // 一致の開始位置（コードポイント単位）
  std::size_t start;
  // パターンの番号
  std::size_t pattern;
};

/*
{
  "責務": "パターン集合から Aho-Corasick のオートマトン（トライ木と失敗リンク）を作り、本文を 1 回走査して全一致を返す",
  "処理": [
    "各パターンを UTF-8 から検査してコードポイント列に変換し、トライ木へ登録する",
    "幅優先探索で各ノードの失敗リンクと、出力を持つ接尾辞への辞書リンクを作る",
    "find_all で本文のコードポイントを順に読み、失敗リンクをたどって一致を集める"
  ],
  "引数": {
    "patterns": "検索するパターンの列（UTF-8）。空のパターンは不可"
  },
  "戻り値": "コンストラクタは値を返さない。find_all は一致の列を返す",
  "副作用": {
    "内部状態": "トライ木・失敗リンク・辞書リンクを構築する（生成後は変更しない）"
  },
  "エラー": {
    "std::invalid_argument": "空のパターン、または不正な UTF-8 のパターンがあるとき"
  },
  "補足": [
    "一致の並びは開始位置の昇順、同じ開始位置ではパターン番号の昇順です",
    "計算量は、パターン全長を m、本文のコードポイント数を n、一致数を z として、構築が O(m)、走査が O(n + z) です（トライの分岐を map で持つため、log の係数が付きます）"
  ]
}
*/
class automaton {
 public:
  /*
  {
    "責務": "パターン列からオートマトンを構築する",
    "処理": [
      "各パターンを検査し、コードポイント列としてトライ木へ登録する",
      "パターンの長さ（コードポイント数）を記録する",
      "失敗リンクと辞書リンクを幅優先探索で作る"
    ],
    "引数": {
      "patterns": "検索するパターンの列（UTF-8）"
    },
    "戻り値": {},
    "副作用": {
      "内部状態": "ノード列とパターン長の列を作る"
    },
    "エラー": {
      "std::invalid_argument": "空のパターン、または不正な UTF-8 のパターンがあるとき",
      "std::bad_alloc": "メモリ確保に失敗したとき"
    },
    "補足": [
      "空の列を渡すと、どの本文でも一致は 0 件になります"
    ]
  }
  */
  explicit automaton(const std::vector<std::string> &patterns) {
    // 根のノードを作る
    nodes_.emplace_back();
    lengths_.reserve(patterns.size());

    for (std::size_t p = 0; p < patterns.size(); ++p) {
      std::vector<std::uint32_t> cps = decode_utf8(patterns[p]);
      if (cps.empty()) {
        throw std::invalid_argument("jp_aho_corasick: 空のパターンは使えません");
      }

      // 文字をたどり、無いノードは作りながら進む
      std::size_t cur = 0;
      for (std::uint32_t c : cps) {
        auto it = nodes_[cur].next.find(c);
        if (it == nodes_[cur].next.end()) {
          nodes_.emplace_back();
          const std::size_t created = nodes_.size() - 1;
          nodes_[cur].next.emplace(c, created);
          cur = created;
        } else {
          cur = it->second;
        }
      }

      // このパターンの終端ノードに、パターン番号を登録する
      nodes_[cur].outputs.push_back(p);
      lengths_.push_back(cps.size());
    }

    build_links();
  }

  /*
  {
    "責務": "本文から、すべてのパターンの一致を探す",
    "処理": [
      "本文を UTF-8 から検査してコードポイント列に変換する",
      "各コードポイントで状態を進め、一致しない時は失敗リンクをたどる",
      "現在の状態から辞書リンクをたどり、終わる位置の一致を集める",
      "結果を開始位置、パターン番号の順に並べる"
    ],
    "引数": {
      "text": "探す対象の本文（UTF-8）"
    },
    "戻り値": "一致の列。開始位置の昇順、同じ開始位置ではパターン番号の昇順。一致が無ければ空",
    "副作用": {},
    "エラー": {
      "std::invalid_argument": "本文が不正な UTF-8 のとき",
      "std::bad_alloc": "結果の確保に失敗したとき"
    },
    "補足": [
      "重なる一致も、すべて返します",
      "空の本文は空の列を返します"
    ]
  }
  */
  std::vector<match> find_all(std::string_view text) const {
    const std::vector<std::uint32_t> cps = decode_utf8(text);
    std::vector<match> result;

    std::size_t state = 0;
    for (std::size_t i = 0; i < cps.size(); ++i) {
      const std::uint32_t c = cps[i];

      // 次の文字へ進めない間は、失敗リンクで短い接尾辞へ戻る
      while (state != 0 && nodes_[state].next.find(c) == nodes_[state].next.end()) {
        state = nodes_[state].fail;
      }
      auto it = nodes_[state].next.find(c);
      if (it != nodes_[state].next.end()) {
        state = it->second;
      }

      // 現在の状態から辞書リンクをたどり、i で終わる一致をすべて集める
      for (std::size_t s = state; s != npos; s = nodes_[s].dict) {
        for (std::size_t p : nodes_[s].outputs) {
          result.push_back(match{i + 1 - lengths_[p], p});
        }
      }
    }

    std::sort(result.begin(), result.end(), [](const match &a, const match &b) {
      if (a.start != b.start) {
        return a.start < b.start;
      }
      return a.pattern < b.pattern;
    });
    return result;
  }

 private:
  // 無いことを表す番号
  static constexpr std::size_t npos = static_cast<std::size_t>(-1);

  /*
  {
    "責務": "トライ木の 1 ノードを表す",
    "フィールド": {
      "next": "次のコードポイントから子ノードへの対応",
      "fail": "失敗リンク。この文字列の最長の真の接尾辞に対応するノード",
      "dict": "辞書リンク。失敗リンクをたどって最初に出力を持つノード（無ければ npos）",
      "outputs": "このノードで終わるパターンの番号の列"
    },
    "処理": [],
    "引数": {},
    "戻り値": {},
    "副作用": {},
    "エラー": {},
    "補足": [
      "根ノードの fail は 0、dict は npos です"
    ]
  }
  */
  struct node {
    // 子ノードへの対応
    std::map<std::uint32_t, std::size_t> next;
    // 失敗リンク
    std::size_t fail = 0;
    // 辞書リンク
    std::size_t dict = npos;
    // このノードで終わるパターンの番号
    std::vector<std::size_t> outputs;
  };

  /*
  {
    "責務": "UTF-8 の文字列を、コードポイントの列に変換する（厳密に検査する）",
    "処理": [
      "先頭バイトから系列の長さを決め、続きのバイトが 10xxxxxx であるかを検査する",
      "過長表現、サロゲート、U+10FFFF を超える値を不正とする",
      "変換したコードポイントを順に追加する"
    ],
    "引数": {
      "text": "変換する UTF-8 の文字列"
    },
    "戻り値": "コードポイントの列",
    "副作用": {},
    "エラー": {
      "std::invalid_argument": "不正な UTF-8 のとき（途中で切れた系列を含む）"
    },
    "補足": [
      "static 関数で、オートマトンの状態には依存しません"
    ]
  }
  */
  static std::vector<std::uint32_t> decode_utf8(std::string_view text) {
    std::vector<std::uint32_t> out;
    out.reserve(text.size());

    std::size_t i = 0;
    while (i < text.size()) {
      const auto b0 = static_cast<std::uint32_t>(static_cast<unsigned char>(text[i]));
      if (b0 < 0x80) {
        out.push_back(b0);
        ++i;
        continue;
      }

      // 先頭バイトから、系列の長さと初期値と最小値を決める
      std::size_t len = 0;
      std::uint32_t cp = 0;
      std::uint32_t min_value = 0;
      if ((b0 & 0xE0U) == 0xC0U) {
        len = 2;
        cp = b0 & 0x1FU;
        min_value = 0x80U;
      } else if ((b0 & 0xF0U) == 0xE0U) {
        len = 3;
        cp = b0 & 0x0FU;
        min_value = 0x800U;
      } else if ((b0 & 0xF8U) == 0xF0U) {
        len = 4;
        cp = b0 & 0x07U;
        min_value = 0x10000U;
      } else {
        throw std::invalid_argument("jp_aho_corasick: 不正な UTF-8 です（先頭バイト）");
      }

      if (i + len > text.size()) {
        throw std::invalid_argument("jp_aho_corasick: 不正な UTF-8 です（系列が途中で切れています）");
      }

      // 続きのバイトは 10xxxxxx でなければならない
      for (std::size_t k = 1; k < len; ++k) {
        const auto b = static_cast<std::uint32_t>(static_cast<unsigned char>(text[i + k]));
        if ((b & 0xC0U) != 0x80U) {
          throw std::invalid_argument("jp_aho_corasick: 不正な UTF-8 です（続きのバイト）");
        }
        cp = (cp << 6U) | (b & 0x3FU);
      }

      // 過長表現、サロゲート、範囲外を除く
      if (cp < min_value || cp > 0x10FFFFU || (cp >= 0xD800U && cp <= 0xDFFFU)) {
        throw std::invalid_argument("jp_aho_corasick: 不正な UTF-8 です（値の範囲）");
      }

      out.push_back(cp);
      i += len;
    }
    return out;
  }

  /*
  {
    "責務": "トライ木の全ノードに、失敗リンクと辞書リンクを幅優先探索で設定する",
    "処理": [
      "根の子を深さ 1 として、キューに入れる（失敗リンクは根）",
      "キューから取り出したノードの各子について、親の失敗リンクをたどって接続先を探す",
      "子の辞書リンクを、失敗先が出力を持てばその失敗先、無ければ失敗先の辞書リンクとする"
    ],
    "引数": {},
    "戻り値": {},
    "副作用": {
      "内部状態": "各ノードの fail と dict を設定する"
    },
    "エラー": {},
    "補足": [
      "深さの小さい順に処理するため、失敗先は必ず先に設定済みです"
    ]
  }
  */
  void build_links() {
    std::vector<std::size_t> queue;
    for (const auto &entry : nodes_[0].next) {
      queue.push_back(entry.second);
    }

    for (std::size_t head = 0; head < queue.size(); ++head) {
      const std::size_t u = queue[head];
      for (const auto &entry : nodes_[u].next) {
        const std::uint32_t c = entry.first;
        const std::size_t v = entry.second;

        // u の失敗先から、c で進める最も長い接尾辞を探す
        std::size_t f = nodes_[u].fail;
        while (f != 0 && nodes_[f].next.find(c) == nodes_[f].next.end()) {
          f = nodes_[f].fail;
        }
        std::size_t fail_to = 0;
        auto it = nodes_[f].next.find(c);
        if (it != nodes_[f].next.end()) {
          fail_to = it->second;
        }

        nodes_[v].fail = fail_to;
        nodes_[v].dict = nodes_[fail_to].outputs.empty() ? nodes_[fail_to].dict : fail_to;
        queue.push_back(v);
      }
    }
  }

  // トライ木のノード列（先頭が根）
  std::vector<node> nodes_;
  // パターンの長さ（コードポイント数）。番号は patterns の順
  std::vector<std::size_t> lengths_;
};

}  // namespace jp_aho_corasick

#endif  // JP_AHO_CORASICK_HPP
