#pragma once

#include <cstddef>
#include <limits>
#include <stdexcept>
#include <vector>

namespace jp_fenwick {

namespace detail {

/*
{
  "責務": { "checked_add": "2 つの long long の和を、オーバーフローを検査して求める" },
  "処理": [
    "b が正なら、a + b が最大値を超えるかを確かめる",
    "b が負なら、a + b が最小値を下回るかを確かめる",
    "超えれば std::overflow_error を投げ、超えなければ和を返す"
  ],
  "引数": {
    "a": "被加数",
    "b": "加数"
  },
  "戻り値": { "和": "a + b。オーバーフローしない場合のみ" },
  "副作用": {},
  "エラー": { "std::overflow_error": "和が long long の範囲を超える" },
  "補足": ["符号付き整数のオーバーフローは未定義動作なので、加算の前に検査する"]
}
*/
inline long long checked_add(long long a, long long b) {
    // 正の加数で最大値を超える場合（b が正のとき max - b は負にならない）
    if (b > 0 && a > std::numeric_limits<long long>::max() - b) {
        throw std::overflow_error("jp_fenwick: 和が long long の範囲を超えました");
    }
    // 負の加数で最小値を下回る場合（b が負のとき min - b は正にならない）
    if (b < 0 && a < std::numeric_limits<long long>::min() - b) {
        throw std::overflow_error("jp_fenwick: 和が long long の範囲を超えました");
    }
    return a + b;
}

/*
{
  "責務": { "checked_sub": "2 つの long long の差を、オーバーフローを検査して求める" },
  "処理": [
    "b が正なら、a - b が最小値を下回るかを確かめる",
    "b が負なら、a - b が最大値を超えるかを確かめる",
    "超えれば std::overflow_error を投げ、超えなければ差を返す"
  ],
  "引数": {
    "a": "被減数",
    "b": "減数"
  },
  "戻り値": { "差": "a - b。オーバーフローしない場合のみ" },
  "副作用": {},
  "エラー": { "std::overflow_error": "差が long long の範囲を超える" },
  "補足": ["区間和を 2 つの先頭の和の差で求めるときに使う"]
}
*/
inline long long checked_sub(long long a, long long b) {
    // 正の減数で最小値を下回る場合（b が正のとき min + b は負にならない）
    if (b > 0 && a < std::numeric_limits<long long>::min() + b) {
        throw std::overflow_error("jp_fenwick: 差が long long の範囲を超えました");
    }
    // 負の減数で最大値を超える場合（b が負のとき max + b は正にならない）
    if (b < 0 && a > std::numeric_limits<long long>::max() + b) {
        throw std::overflow_error("jp_fenwick: 差が long long の範囲を超えました");
    }
    return a - b;
}

/*
{
  "責務": { "lowbit": "値の最も下の 1 ビットだけを残した値を返す" },
  "処理": [
    "符号なしの否定に 1 を足し、値とのビット積を取る"
  ],
  "引数": {
    "x": "対象の正の値"
  },
  "戻り値": { "低位ビット": "x の最も下の立っているビットの値" },
  "副作用": {},
  "エラー": {},
  "補足": ["Fenwick 木で、次に担当する添字へ進む・戻るときに使う"]
}
*/
inline std::size_t lowbit(std::size_t x) {
    return x & (~x + 1);
}

}  // namespace detail

/*
{
  "責務": { "fenwick_tree": "数値列に対して、点の加算と先頭からの和の問い合わせを対数時間で行う Fenwick 木" },
  "処理": [
    "内部の配列で、各添字が担当する区間の和を持つ",
    "add は担当区間に含まれるすべての添字へ値を加える",
    "prefix_sum は担当区間を飛び飛びにたどって和を積む"
  ],
  "引数": {},
  "戻り値": {},
  "フィールド": {
    "n_": "要素数（位置は 0 から n_ - 1）",
    "tree_": "1 始まりの添字を使う内部配列。大きさは n_ + 1 で、先頭は使わない"
  },
  "副作用": {},
  "エラー": {},
  "補足": [
    "所有権は内部の vector のみ。コピーと移動は既定の動作",
    "要素の初期値はすべて 0"
  ]
}
*/
class fenwick_tree {
public:
    /*
    {
      "責務": { "fenwick_tree": "要素数 n の、すべて 0 の Fenwick 木を作る" },
      "処理": [
        "要素数が size_t の最大値なら std::length_error を投げる",
        "n + 1 個の 0 を持つ内部配列を作る"
      ],
      "引数": {
        "n": "要素数（0 でもよい）"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": { "std::length_error": "n が size_t の最大値（n + 1 が作れない）" },
      "補足": ["explicit とし、数値から暗黙に変換されないようにする"]
    }
    */
    explicit fenwick_tree(std::size_t n) : n_(n), tree_(checked_size(n), 0) {}

    /*
    {
      "責務": { "add": "位置 i に値 delta を加える" },
      "処理": [
        "i が要素数の範囲内かを検査する",
        "i を担当する添字を順にたどり、書き込む前に全部の新しい値がオーバーフローしないか検査する",
        "検査が通れば、同じ添字へ delta を加える"
      ],
      "引数": {
        "i": "位置（0 始まり）",
        "delta": "加える値（負の値も可）"
      },
      "戻り値": {},
      "副作用": { "内部配列": "担当する添字の値を更新する" },
      "エラー": {
        "std::out_of_range": "i が要素数以上",
        "std::overflow_error": "担当する区間の和が long long の範囲を超える（この場合、木は変わらない）"
      },
      "補足": [
        "検査を先に全部行うので、例外が出ても木の内容は壊れない",
        "位置と加える値は、設計書の署名どおり順序を固定する。引数の取り違えは clang-tidy の easily-swappable 警告になるが、署名を変えないため抑制している"
      ]
    }
    */
    void add(std::size_t i, long long delta) {  // NOLINT(bugprone-easily-swappable-parameters)
        check_index(i);
        // 位置 i を担当する添字（1 始まり）を順にたどる
        // まず書き込まずに全部の新しい値を検査する
        for (std::size_t j = i + 1; j <= n_; j += detail::lowbit(j)) {
            static_cast<void>(detail::checked_add(tree_[j], delta));
        }
        // 検査が通ったので、同じ添字へ値を加える
        for (std::size_t j = i + 1; j <= n_; j += detail::lowbit(j)) {
            tree_[j] += delta;
        }
    }

    /*
    {
      "責務": { "prefix_sum": "位置 0 から位置 i までの和（両端を含む）を返す" },
      "処理": [
        "i が要素数の範囲内かを検査する",
        "添字 i + 1 から、低位ビットを引きながら 0 になるまでたどる",
        "たどった各添字の値を、オーバーフローを検査しながら足す"
      ],
      "引数": {
        "i": "位置（0 始まり）"
      },
      "戻り値": { "和": "位置 0 から i までの和" },
      "副作用": {},
      "エラー": {
        "std::out_of_range": "i が要素数以上",
        "std::overflow_error": "途中の和が long long の範囲を超える"
      },
      "補足": ["計算量は O(log n)"]
    }
    */
    long long prefix_sum(std::size_t i) const {
        check_index(i);
        long long sum = 0;
        // 添字 i + 1 から、最も下の 1 ビットを引きながら和を積む
        for (std::size_t j = i + 1; j > 0; j -= detail::lowbit(j)) {
            sum = detail::checked_add(sum, tree_[j]);
        }
        return sum;
    }

    /*
    {
      "責務": { "range_sum": "位置 l から位置 r までの和（両端を含む）を返す" },
      "処理": [
        "l と r が要素数の範囲内かを検査する",
        "l > r なら std::invalid_argument を投げる",
        "l が 0 なら prefix_sum(r) を返す",
        "そうでなければ prefix_sum(r) から prefix_sum(l - 1) を引く"
      ],
      "引数": {
        "l": "区間の始まり（0 始まり、両端を含む）",
        "r": "区間の終わり（0 始まり、両端を含む）"
      },
      "戻り値": { "和": "位置 l から r までの和" },
      "副作用": {},
      "エラー": {
        "std::out_of_range": "l または r が要素数以上",
        "std::invalid_argument": "l > r",
        "std::overflow_error": "途中の和または差が long long の範囲を超える"
      },
      "補足": [
        "範囲外の検査を、l > r の検査より先に行う",
        "結果だけが範囲内でも、途中の先頭の和が超えれば投げる（実装上の制限）"
      ]
    }
    */
    long long range_sum(std::size_t l, std::size_t r) const {
        check_index(l);
        check_index(r);
        if (l > r) {
            throw std::invalid_argument("jp_fenwick: l が r より大きいです");
        }
        if (l == 0) {
            return prefix_sum(r);
        }
        return detail::checked_sub(prefix_sum(r), prefix_sum(l - 1));
    }

private:
    /*
    {
      "責務": { "checked_size": "要素数から内部配列の大きさ（要素数 + 1）を求める" },
      "処理": [
        "n が size_t の最大値なら std::length_error を投げる",
        "そうでなければ n + 1 を返す"
      ],
      "引数": {
        "n": "要素数"
      },
      "戻り値": { "大きさ": "n + 1" },
      "副作用": {},
      "エラー": { "std::length_error": "n + 1 が表せない" },
      "補足": ["コンストラクタの初期化子で使う"]
    }
    */
    static std::size_t checked_size(std::size_t n) {
        if (n == std::numeric_limits<std::size_t>::max()) {
            throw std::length_error("jp_fenwick: 要素数が大きすぎます");
        }
        return n + 1;
    }

    /*
    {
      "責務": { "check_index": "位置が要素数の範囲内かを検査する" },
      "処理": [
        "i が要素数以上なら std::out_of_range を投げる"
      ],
      "引数": {
        "i": "検査する位置（0 始まり）"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": { "std::out_of_range": "i が要素数以上" },
      "補足": []
    }
    */
    void check_index(std::size_t i) const {
        if (i >= n_) {
            throw std::out_of_range("jp_fenwick: 位置が範囲外です");
        }
    }

    // 要素数（位置は 0 から n_ - 1）
    std::size_t n_;
    // 1 始まりの添字を使う内部配列（先頭は使わない）
    std::vector<long long> tree_;
};

/*
{
  "責務": { "構築": "要素数 n の、すべて 0 の Fenwick 木を作る（fenwick_tree の日本語の別名）" },
  "処理": [
    "fenwick_tree(n) を返す"
  ],
  "引数": {
    "n": "要素数"
  },
  "戻り値": { "木": "要素数 n の Fenwick 木" },
  "副作用": {},
  "エラー": { "std::length_error": "n が size_t の最大値" },
  "補足": ["日本語の別名は、同名の inline 関数として UTF-8 の識別子で提供する"]
}
*/
inline fenwick_tree 構築(std::size_t n) {
    return fenwick_tree(n);
}

/*
{
  "責務": { "加算": "位置 i に値 delta を加える（fenwick_tree::add の日本語の別名）" },
  "処理": [
    "t.add(i, delta) を呼ぶ"
  ],
  "引数": {
    "t": "対象の Fenwick 木",
    "i": "位置（0 始まり）",
    "delta": "加える値"
  },
  "戻り値": {},
  "副作用": { "t": "担当する添字の値を更新する" },
  "エラー": { "std::out_of_range": "i が要素数以上", "std::overflow_error": "和が範囲を超える" },
  "補足": ["日本語の別名は、同名の inline 関数として UTF-8 の識別子で提供する"]
}
*/
inline void 加算(fenwick_tree& t, std::size_t i, long long delta) {
    t.add(i, delta);
}

/*
{
  "責務": { "先頭の和": "位置 0 から i までの和を返す（fenwick_tree::prefix_sum の日本語の別名）" },
  "処理": [
    "t.prefix_sum(i) を返す"
  ],
  "引数": {
    "t": "対象の Fenwick 木",
    "i": "位置（0 始まり、両端を含む）"
  },
  "戻り値": { "和": "位置 0 から i までの和" },
  "副作用": {},
  "エラー": { "std::out_of_range": "i が要素数以上", "std::overflow_error": "途中の和が範囲を超える" },
  "補足": ["日本語の別名は、同名の inline 関数として UTF-8 の識別子で提供する"]
}
*/
inline long long 先頭の和(const fenwick_tree& t, std::size_t i) {
    return t.prefix_sum(i);
}

/*
{
  "責務": { "区間和": "位置 l から r までの和を返す（fenwick_tree::range_sum の日本語の別名）" },
  "処理": [
    "t.range_sum(l, r) を返す"
  ],
  "引数": {
    "t": "対象の Fenwick 木",
    "l": "区間の始まり（0 始まり、両端を含む）",
    "r": "区間の終わり（0 始まり、両端を含む）"
  },
  "戻り値": { "和": "位置 l から r までの和" },
  "副作用": {},
  "エラー": {
    "std::out_of_range": "l または r が要素数以上",
    "std::invalid_argument": "l > r",
    "std::overflow_error": "途中の和または差が範囲を超える"
  },
  "補足": ["日本語の別名は、同名の inline 関数として UTF-8 の識別子で提供する"]
}
*/
inline long long 区間和(const fenwick_tree& t, std::size_t l, std::size_t r) {
    return t.range_sum(l, r);
}

}  // namespace jp_fenwick
