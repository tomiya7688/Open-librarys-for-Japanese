#pragma once

#include <algorithm>
#include <cstddef>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace jp_bktree {

/*
{
  "責務": { "decode_utf8": "UTF-8 のバイト列を、コードポイントの列へ変換する（不正なバイトは 1 バイトずつ別の値にする）" },
  "処理": [
    "先頭バイトから、続くバイトの数（0 から 3）と最小の値を決める",
    "続くバイトが正しい継続バイトで、過長符号・サロゲート・0x10FFFF 超えでないか確かめる",
    "正しければコードポイントを出力して続きへ進む",
    "不正なら先頭の 1 バイトを 0x110000 + バイト値として出力し、1 バイトだけ進む"
  ],
  "引数": {
    "text": "変換するバイト列"
  },
  "戻り値": {
    "cps": "コードポイントの列。不正バイトは 0x110000 以上の値になる"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "正しい UTF-8 のコードポイントは 0x10FFFF 以下なので、不正バイトの値と衝突しない",
    "この変換は単射であり、異なるバイト列は異なるコードポイント列になる"
  ]
}
*/
inline std::u32string decode_utf8(std::string_view text) {
    std::u32string cps;
    cps.reserve(text.size());
    std::size_t i = 0;
    while (i < text.size()) {
        const unsigned char lead = static_cast<unsigned char>(text[i]);
        // 先頭バイトから、続くバイトの数と符号化の最小値を決める
        std::size_t extra = 0;
        char32_t value = 0;
        char32_t min_value = 0;
        if (lead < 0x80) {
            cps.push_back(static_cast<char32_t>(lead));
            ++i;
            continue;
        } else if ((lead & 0xE0) == 0xC0) {
            extra = 1;
            value = lead & 0x1F;
            min_value = 0x80;
        } else if ((lead & 0xF0) == 0xE0) {
            extra = 2;
            value = lead & 0x0F;
            min_value = 0x800;
        } else if ((lead & 0xF8) == 0xF0) {
            extra = 3;
            value = lead & 0x07;
            min_value = 0x10000;
        } else {
            // 継続バイトだけ、または 0xF8 以上の先頭バイトは不正
            cps.push_back(static_cast<char32_t>(0x110000 + lead));
            ++i;
            continue;
        }
        // 続くバイトが足りるか、全て継続バイト（10xxxxxx）かを確かめる
        bool ok = i + extra < text.size();
        for (std::size_t k = 1; ok && k <= extra; ++k) {
            const unsigned char c = static_cast<unsigned char>(text[i + k]);
            if ((c & 0xC0) != 0x80) {
                ok = false;
                break;
            }
            value = (value << 6) | (c & 0x3F);
        }
        // 過長符号・サロゲート・範囲外を除外する
        if (ok && (value < min_value || value > 0x10FFFF || (value >= 0xD800 && value <= 0xDFFF))) {
            ok = false;
        }
        if (ok) {
            cps.push_back(value);
            i += extra + 1;
        } else {
            cps.push_back(static_cast<char32_t>(0x110000 + lead));
            ++i;
        }
    }
    return cps;
}

/*
{
  "責務": { "levenshtein_distance": "2 つの文字列の編集距離（挿入・削除・置換の最小回数）をコードポイント単位で求める" },
  "処理": [
    "両方の文字列をコードポイントの列へ変換する",
    "1 行分の DP 表を使い、上の行と左の値から最小値を求めて行を進める",
    "最後の行の末尾の値を返す"
  ],
  "引数": {
    "a": "比較する 1 つ目の文字列（UTF-8）",
    "b": "比較する 2 つ目の文字列（UTF-8）"
  },
  "戻り値": {
    "distance": "編集距離（0 以上）。同じ文字列なら 0"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "この距離は三角不等式を満たすため、BK 木の探索で枝刈りに使える",
    "計算量は O(len(a) × len(b)) で、メモリは短い方の長さに比例する"
  ]
}
*/
inline std::size_t levenshtein_distance(std::string_view a, std::string_view b) {
    const std::u32string s = decode_utf8(a);
    const std::u32string t = decode_utf8(b);
    // 長さが短い方を列方向にして、DP の行のメモリを小さくする
    const std::u32string& rows = (s.size() >= t.size()) ? s : t;
    const std::u32string& cols = (s.size() >= t.size()) ? t : s;
    // prev[j] は rows の空の接頭辞と cols の長さ j の接頭辞の距離
    std::vector<std::size_t> prev(cols.size() + 1);
    for (std::size_t j = 0; j <= cols.size(); ++j) {
        prev[j] = j;
    }
    std::vector<std::size_t> curr(cols.size() + 1);
    for (std::size_t i = 1; i <= rows.size(); ++i) {
        curr[0] = i;
        for (std::size_t j = 1; j <= cols.size(); ++j) {
            // 文字が同じなら置換の費用は 0
            const std::size_t cost = (rows[i - 1] == cols[j - 1]) ? 0 : 1;
            curr[j] = std::min({prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost});
        }
        std::swap(prev, curr);
    }
    return prev[cols.size()];
}

/*
{
  "責務": { "BkNode": "BK 木の 1 つの頂点。語と、親からの距離ごとの子を持つ" },
  "フィールド": {
    "word": "この頂点が表す語（UTF-8 のバイト列）",
    "children": "親の語との距離 → nodes の添字。同じ距離の子は 1 つだけ持つ"
  },
  "処理": [],
  "補足": ["子の添字は BkTree::nodes の位置を指す"]
}
*/
struct BkNode {
    std::string word;
    std::map<std::size_t, std::size_t> children;
};

/*
{
  "責務": { "BkTree": "編集距離を距離関数とする BK 木。閾値以下の距離にある語を探す" },
  "フィールド": {
    "nodes": "全ての頂点を追加順に並べた配列。nodes[0] が根（空の木なら空）"
  },
  "処理": [
    "bktree_new で空の木を作る",
    "bktree_insert で語を追加する。同じ語は追加しない",
    "bktree_search で、問い合わせの語から閾値以下の距離にある語を探す"
  ],
  "補足": [
    "頂点は配列で持つため、追加で既存の添字は変わらない",
    "フィールドを直接書き換えると木の不変条件が崩れるため、通常は関数経由で使う"
  ]
}
*/
struct BkTree {
    std::vector<BkNode> nodes;
};

/*
{
  "責務": { "bktree_new": "空の BK 木を作る" },
  "処理": ["頂点を持たない木を返す"],
  "引数": {},
  "戻り値": {
    "tree": "空の BK 木"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["空の木に対する検索は、空の結果を返す"]
}
*/
inline BkTree bktree_new() {
    return BkTree{};
}

/*
{
  "責務": { "bktree_insert": "語を BK 木へ追加する。既にあれば追加しない" },
  "処理": [
    "木が空なら、語を根として追加して戻る",
    "現在の頂点の語と、追加する語の編集距離を求める",
    "同じ語が見つかれば追加せず false を返す",
    "同じ距離の子がなければ、語を新しい頂点として子に付けて true を返す",
    "同じ距離の子があれば、その子へ進んで繰り返す"
  ],
  "引数": {
    "tree": "追加先の BK 木",
    "word": "追加する語（UTF-8 のバイト列）"
  },
  "戻り値": {
    "added": "新しく追加した時は true、既にあって追加しなかった時は false"
  },
  "副作用": { "tree.nodes": "新しい頂点を末尾に追加することがある" },
  "エラー": {},
  "補足": [
    "同一の語は編集距離 0 の位置に必ず見つかるため、重複は追加されない",
    "探索は反復で行い、木の深さで再帰が深くなることはない"
  ]
}
*/
inline bool bktree_insert(BkTree& tree, std::string_view word) {
    if (tree.nodes.empty()) {
        tree.nodes.push_back(BkNode{std::string(word), {}});
        return true;
    }
    // 今比較している頂点の添字
    std::size_t current = 0;
    while (true) {
        if (tree.nodes[current].word == word) {
            return false;
        }
        const std::size_t distance = levenshtein_distance(word, tree.nodes[current].word);
        const auto found = tree.nodes[current].children.find(distance);
        if (found == tree.nodes[current].children.end()) {
            // 同じ距離の子がないので、新しい頂点をここへ付ける
            const std::size_t added = tree.nodes.size();
            tree.nodes.push_back(BkNode{std::string(word), {}});
            tree.nodes[current].children.emplace(distance, added);
            return true;
        }
        current = found->second;
    }
}

/*
{
  "責務": { "bktree_search": "問い合わせの語から閾値以下の編集距離にある語を全て返す" },
  "処理": [
    "閾値が負なら std::invalid_argument を投げる",
    "木が空なら空の結果を返す",
    "未処理の頂点を積んだ作業用の配列から頂点を取り出し、問い合わせとの距離を求める",
    "距離が閾値以下なら結果に加える",
    "距離 d の子のうち、距離が d - 閾値 から d + 閾値 の範囲にあるものだけを未処理へ積む",
    "作業用の配列が空になったら、結果を辞書順に並べて返す"
  ],
  "引数": {
    "tree": "検索する BK 木",
    "query": "問い合わせの語（UTF-8 のバイト列）",
    "threshold": "許す編集距離の上限（0 以上）。0 なら完全一致だけ返す"
  },
  "戻り値": {
    "matches": "閾値以下の編集距離にある語の列。辞書順に並ぶ"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "閾値が負の数"
  },
  "補足": [
    "三角不等式により、範囲外の子の部分木には閾値以下の語が存在しない",
    "結果は重複しない（木には同じ語が 1 つだけ入るため）"
  ]
}
*/
inline std::vector<std::string> bktree_search(const BkTree& tree, std::string_view query, int threshold) {
    if (threshold < 0) {
        throw std::invalid_argument("jp_bktree: 閾値は 0 以上が必要です");
    }
    std::vector<std::string> matches;
    if (tree.nodes.empty()) {
        return matches;
    }
    const std::size_t limit = static_cast<std::size_t>(threshold);
    // これから調べる頂点の添字
    std::vector<std::size_t> pending{0};
    while (!pending.empty()) {
        const std::size_t current = pending.back();
        pending.pop_back();
        const BkNode& node = tree.nodes[current];
        const std::size_t distance = levenshtein_distance(query, node.word);
        if (distance <= limit) {
            matches.push_back(node.word);
        }
        // 子の距離 k が [distance - limit, distance + limit] に入るものだけ調べる
        const std::size_t low = (distance > limit) ? distance - limit : 0;
        const std::size_t high = distance + limit;
        for (auto it = node.children.lower_bound(low); it != node.children.end() && it->first <= high; ++it) {
            pending.push_back(it->second);
        }
    }
    std::sort(matches.begin(), matches.end());
    return matches;
}

/*
{
  "責務": { "BK木_作成": "bktree_new の日本語の別名" },
  "処理": ["bktree_new にそのまま委譲する"],
  "引数": {},
  "戻り値": {
    "tree": "空の BK 木"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline BkTree BK木_作成() {
    return bktree_new();
}

/*
{
  "責務": { "BK木_追加": "bktree_insert の日本語の別名" },
  "処理": ["bktree_insert にそのまま委譲する"],
  "引数": {
    "tree": "追加先の BK 木",
    "word": "追加する語（UTF-8 のバイト列）"
  },
  "戻り値": {
    "added": "新しく追加した時は true、既にあった時は false"
  },
  "副作用": { "tree.nodes": "新しい頂点を末尾に追加することがある" },
  "エラー": {},
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline bool BK木_追加(BkTree& tree, std::string_view word) {
    return bktree_insert(tree, word);
}

/*
{
  "責務": { "BK木_検索": "bktree_search の日本語の別名" },
  "処理": ["bktree_search にそのまま委譲する"],
  "引数": {
    "tree": "検索する BK 木",
    "query": "問い合わせの語（UTF-8 のバイト列）",
    "threshold": "許す編集距離の上限（0 以上）"
  },
  "戻り値": {
    "matches": "閾値以下の編集距離にある語の列。辞書順に並ぶ"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "閾値が負の数"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::vector<std::string> BK木_検索(const BkTree& tree, std::string_view query, int threshold) {
    return bktree_search(tree, query, threshold);
}

}  // namespace jp_bktree
