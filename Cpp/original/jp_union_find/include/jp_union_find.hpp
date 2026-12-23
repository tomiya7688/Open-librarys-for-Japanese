#pragma once

#include <cstddef>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace jp_union_find {

/*
{
  "責務": { "union_find": "要素を群に分け、群の併合と同一群の判定を、経路圧縮と union by size で行う" },
  "処理": [
    "各要素を単独の群（自分が代表）として作る",
    "併合のたびに、小さい群を大きい群の下へつなぐ（union by size）",
    "代表の探索では、通った要素を代表へ直接つなぎ直す（経路圧縮）"
  ],
  "引数": {
    "n": "要素数（0 から n - 1 の要素を扱う）"
  },
  "戻り値": {},
  "副作用": {},
  "エラー": {
    "std::out_of_range": "find・unite・same に n 以上の要素を渡した場合（各メソッドを参照）"
  },
  "補足": [
    "コピーは既定の動作（内部の vector を複製する）",
    "計算量は、1 回の操作あたり償却 O(α(n))（α はアッカーマン関数の逆関数）"
  ]
}
*/
class union_find {
public:
    /*
    {
      "責務": { "構築": "要素数 n の集合を作り、各要素を単独の群にする" },
      "処理": [
        "親の配列を、要素 i の親が i になるように作る",
        "群の大きさの配列を 1 で埋める",
        "群の数を n にする"
      ],
      "引数": {
        "n": "要素数"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": {},
      "補足": ["n が 0 のときは、要素を持たない集合になる"]
    }
    */
    explicit union_find(std::size_t n)
        : parent_(n), size_(n, 1), groups_(n) {
        // 各要素を自分自身を代表とする群にする
        for (std::size_t i = 0; i < n; ++i) {
            parent_[i] = i;
        }
    }

    /*
    {
      "責務": { "代表の取得": "要素 x の群の代表元を返す（経路圧縮あり）" },
      "処理": [
        "x の範囲を検査する",
        "親をたどって代表を見つける（反復で行う）",
        "通った要素の親を代表に書き換える（経路圧縮）"
      ],
      "引数": {
        "x": "調べる要素（0 から n - 1）"
      },
      "戻り値": { "代表元": "x が属する群の代表元" },
      "副作用": { "親の配列": "通った要素の親を代表へ書き換える（群の内容は変わらない）" },
      "エラー": {
        "std::out_of_range": "x が要素数以上"
      },
      "補足": ["再帰を使わないため、要素が多い群でもスタックを使い切らない"]
    }
    */
    std::size_t find(std::size_t x) {
        check_range(x, "find");
        // 代表元を見つけるために、親をたどる
        std::size_t root = x;
        while (parent_[root] != root) {
            root = parent_[root];
        }
        // 通った要素を代表へ直接つなぎ直す
        while (parent_[x] != root) {
            const std::size_t next = parent_[x];
            parent_[x] = root;
            x = next;
        }
        return root;
    }

    /*
    {
      "責務": { "併合": "要素 a と b の群を併合し、併合が起きたかを返す" },
      "処理": [
        "a と b の代表元を求める",
        "同じ代表なら何もせず false を返す",
        "群の大きさが小さい方の代表を、大きい方の代表の下へつなぐ",
        "大きさを加算し、群の数を 1 減らして true を返す"
      ],
      "引数": {
        "a": "併合する要素の一方（0 から n - 1）",
        "b": "併合する要素の他方（0 から n - 1）"
      },
      "戻り値": { "併合": "実際に二つの群がまとまったら true、既に同じ群だったら false" },
      "副作用": { "内部の状態": "親・群の大きさ・群の数を更新する" },
      "エラー": {
        "std::out_of_range": "a または b が要素数以上"
      },
      "補足": ["大きさが同じ場合は a 側の代表を残す"]
    }
    */
    bool unite(std::size_t a, std::size_t b) {
        std::size_t ra = find(a);
        std::size_t rb = find(b);
        if (ra == rb) {
            return false;
        }
        // 大きい群の代表を ra に残すため、小さい方を入れ替える
        if (size_[ra] < size_[rb]) {
            std::swap(ra, rb);
        }
        parent_[rb] = ra;
        size_[ra] += size_[rb];
        --groups_;
        return true;
    }

    /*
    {
      "責務": { "同一判定": "要素 a と b が同じ群に属するかを返す" },
      "処理": [
        "a と b の代表元を求める",
        "代表元が同じかを比べる"
      ],
      "引数": {
        "a": "調べる要素の一方（0 から n - 1）",
        "b": "調べる要素の他方（0 から n - 1）"
      },
      "戻り値": { "同一": "同じ群なら true" },
      "副作用": { "親の配列": "find と同じく経路圧縮を行う" },
      "エラー": {
        "std::out_of_range": "a または b が要素数以上"
      },
      "補足": ["a と b が同じ要素なら、範囲内である限り true"]
    }
    */
    bool same(std::size_t a, std::size_t b) {
        return find(a) == find(b);
    }

    /*
    {
      "責務": { "群の数": "現在の群の数を返す" },
      "処理": [
        "内部で数えている群の数を返す"
      ],
      "引数": {},
      "戻り値": { "群の数": "互いに素な群の数（要素数が 0 なら 0）" },
      "副作用": {},
      "エラー": {},
      "補足": ["構築直後は要素数と同じ。成功した unite ごとに 1 減る"]
    }
    */
    std::size_t group_count() const {
        return groups_;
    }

private:
    /*
    {
      "責務": { "check_range": "要素番号が範囲内かを検査する" },
      "処理": [
        "x が要素数未満かを調べる",
        "範囲外なら std::out_of_range を投げる"
      ],
      "引数": {
        "x": "検査する要素番号",
        "where": "エラー文に出す呼び出し元の名前"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": {
        "std::out_of_range": "x が要素数以上"
      },
      "補足": ["範囲外の要素で親の配列を読むと未定義動作になるため、入口で止める"]
    }
    */
    void check_range(std::size_t x, const char* where) const {
        if (x >= parent_.size()) {
            throw std::out_of_range(std::string("jp_union_find::") + where + ": 要素番号が範囲外です");
        }
    }

    // 各要素の親。代表元は自分自身を指す
    std::vector<std::size_t> parent_;
    // 代表元ごとの群の大きさ（代表元以外の値は使わない）
    std::vector<std::size_t> size_;
    // 現在の群の数
    std::size_t groups_;
};

/*
{
  "責務": { "構築": "union_find の日本語の別名として、要素数 n の素集合を作る" },
  "処理": [ "union_find(n) を呼び、その値をそのまま返す" ],
  "引数": {
    "n": "要素数（0 から n - 1 の要素を扱う）"
  },
  "戻り値": { "集合": "各要素が単独の群になった union_find" },
  "副作用": {},
  "エラー": {},
  "補足": ["処理の内容は union_find の構築子と同じ"]
}
*/
inline union_find 構築(std::size_t n) {
    return union_find(n);
}

/*
{
  "責務": { "代表の取得": "union_find::find の日本語の別名" },
  "処理": [ "集合 uf の find に x を渡し、結果をそのまま返す" ],
  "引数": {
    "uf": "調べる素集合",
    "x": "調べる要素（0 から n - 1）"
  },
  "戻り値": { "代表元": "x が属する群の代表元" },
  "副作用": { "親の配列": "find と同じく経路圧縮を行う" },
  "エラー": {
    "std::out_of_range": "x が要素数以上"
  },
  "補足": ["処理の内容は union_find::find と同じ"]
}
*/
inline std::size_t 代表の取得(union_find& uf, std::size_t x) {
    return uf.find(x);
}

/*
{
  "責務": { "併合": "union_find::unite の日本語の別名" },
  "処理": [ "集合 uf の unite に a と b を渡し、結果をそのまま返す" ],
  "引数": {
    "uf": "併合する素集合",
    "a": "併合する要素の一方（0 から n - 1）",
    "b": "併合する要素の他方（0 から n - 1）"
  },
  "戻り値": { "併合": "実際に二つの群がまとまったら true、既に同じ群だったら false" },
  "副作用": { "内部の状態": "親・群の大きさ・群の数を更新する" },
  "エラー": {
    "std::out_of_range": "a または b が要素数以上"
  },
  "補足": ["処理の内容は union_find::unite と同じ"]
}
*/
inline bool 併合(union_find& uf, std::size_t a, std::size_t b) {
    return uf.unite(a, b);
}

/*
{
  "責務": { "同一判定": "union_find::same の日本語の別名" },
  "処理": [ "集合 uf の same に a と b を渡し、結果をそのまま返す" ],
  "引数": {
    "uf": "調べる素集合",
    "a": "調べる要素の一方（0 から n - 1）",
    "b": "調べる要素の他方（0 から n - 1）"
  },
  "戻り値": { "同一": "同じ群なら true" },
  "副作用": { "親の配列": "find と同じく経路圧縮を行う" },
  "エラー": {
    "std::out_of_range": "a または b が要素数以上"
  },
  "補足": ["処理の内容は union_find::same と同じ"]
}
*/
inline bool 同一判定(union_find& uf, std::size_t a, std::size_t b) {
    return uf.same(a, b);
}

/*
{
  "責務": { "群の数": "union_find::group_count の日本語の別名" },
  "処理": [ "集合 uf の group_count を呼び、結果をそのまま返す" ],
  "引数": {
    "uf": "数える素集合"
  },
  "戻り値": { "群の数": "現在の群の数" },
  "副作用": {},
  "エラー": {},
  "補足": ["処理の内容は union_find::group_count と同じ"]
}
*/
inline std::size_t 群の数(const union_find& uf) {
    return uf.group_count();
}

}  // namespace jp_union_find
