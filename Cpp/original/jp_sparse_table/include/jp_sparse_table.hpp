#pragma once

#include <algorithm>
#include <cstddef>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_sparse_table {

namespace detail {

/*
{
  "責務": { "make_floor_log_table": "1 から n までの、2 を底とする切り捨ての対数の表を作る" },
  "処理": [
    "表の大きさを n + 1 にし、0 と 1 の対数は 0 とする",
    "i の対数を、i / 2 の対数に 1 を足した値として順に埋める"
  ],
  "引数": {
    "n": "表を作る最大の値（列の大きさ）"
  },
  "戻り値": { "lg": "lg[i] が floor(log2(i)) である表（大きさ n + 1）" },
  "副作用": {},
  "エラー": {},
  "補足": ["区間の長さから、使う段（2 の冪の長さ）を定数時間で求めるために使う"]
}
*/
inline std::vector<std::size_t> make_floor_log_table(std::size_t n) {
    std::vector<std::size_t> lg(n + 1, 0);
    for (std::size_t i = 2; i <= n; ++i) {
        // i を 2 で割った値の対数に 1 を足すと、i の切り捨て対数になる
        lg[i] = lg[i / 2] + 1;
    }
    return lg;
}

}  // namespace detail

/*
{
  "責務": { "sparse_table": "静的な列に対して、区間の最小値を定数時間で答える（Sparse table）" },
  "処理": [
    "構築時に、長さ 2^k の区間の最小値を、k ごとの段として前計算する",
    "問い合わせでは、区間を長さ 2^k の重なる 2 つの区間で覆い、その最小を返す"
  ],
  "引数": { "T": "比較（<）とコピーができる値の型" },
  "戻り値": {},
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "空の列で構築した",
    "std::out_of_range": "問い合わせの範囲が列の外か、l が r より大きい"
  },
  "補足": [
    "構築は O(n log n)、問い合わせは O(1)",
    "値は構築後に変更できない（静的な構造）",
    "メモリは O(n log n) 個の T を使う"
  ]
}
*/
template <typename T>
class sparse_table {
public:
    /*
    {
      "責務": { "sparse_table": "値の列から前計算の表を作る" },
      "処理": [
        "空の列なら std::invalid_argument を投げる",
        "段 0 は元の列とし、段 k は長さ 2^k の区間の最小を並べる",
        "段の数は floor(log2(n)) + 1 とする"
      ],
      "引数": {
        "values": "区間最小を問い合わせる元の列（空は不可）"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": { "std::invalid_argument": "values が空" },
      "補足": ["T は値としてコピーされるため、大きな値は計算量とメモリに影響する"]
    }
    */
    explicit sparse_table(const std::vector<T>& values) {
        if (values.empty()) {
            throw std::invalid_argument("jp_sparse_table: 空の列は構築できません");
        }
        const std::size_t n = values.size();
        log_table_ = detail::make_floor_log_table(n);
        // 段の数は floor(log2(n)) + 1。先に確保して、後の push_back で参照が無効にならないようにする
        levels_.reserve(log_table_[n] + 1);
        levels_.push_back(values);
        for (std::size_t k = 1; (std::size_t{1} << k) <= n; ++k) {
            // 段 k の 1 つ前の段（長さ 2^(k-1)）の区間を 2 つ合わせて、長さ 2^k の区間の最小を作る
            const std::size_t half = std::size_t{1} << (k - 1);
            const std::size_t count = n - (std::size_t{1} << k) + 1;
            const std::vector<T>& prev = levels_[k - 1];
            std::vector<T> cur;
            cur.reserve(count);
            for (std::size_t i = 0; i < count; ++i) {
                cur.push_back(std::min(prev[i], prev[i + half]));
            }
            levels_.push_back(std::move(cur));
        }
    }

    /*
    {
      "責務": { "range_min": "位置 l から r までの（両端を含む）最小値を返す" },
      "処理": [
        "l が r より大きい、または r が列の大きさ以上なら std::out_of_range を投げる",
        "区間の長さ len から、長さ 2^k <= len の最大の k を表で求める",
        "段 k の l の値と、段 k の r - 2^k + 1 の値の小さい方を返す"
      ],
      "引数": {
        "l": "区間の左端（含む）",
        "r": "区間の右端（含む）"
      },
      "戻り値": { "min": "区間内の最小値への参照（構築した表の中の値で、この表が生きている間有効）" },
      "副作用": {},
      "エラー": { "std::out_of_range": "l > r、または r >= size()" },
      "補足": ["同じ値が複数あるときは、どちらを返しても値は同じ"]
    }
    */
    const T& range_min(std::size_t l, std::size_t r) const {
        if (l > r || r >= size()) {
            throw std::out_of_range("jp_sparse_table: 範囲が列の外か、l が r より大きいです");
        }
        // 区間の長さで使う段を決める（長さ 2^k 以下で最大の k）
        const std::size_t k = log_table_[r - l + 1];
        const std::vector<T>& row = levels_[k];
        // 長さ 2^k の 2 つの区間（左端 l と、右端 r で終わる区間）で区間全体を覆う
        return std::min(row[l], row[r + 1 - (std::size_t{1} << k)]);
    }

    /*
    {
      "責務": { "区間最小": "range_min の日本語の別名で、位置 l から r までの最小値を返す" },
      "処理": ["range_min(l, r) をそのまま呼んで結果を返す"],
      "引数": {
        "l": "区間の左端（含む）",
        "r": "区間の右端（含む）"
      },
      "戻り値": { "min": "区間内の最小値への参照" },
      "副作用": {},
      "エラー": { "std::out_of_range": "l > r、または r >= size()" },
      "補足": ["名前だけが違う同じ処理。動作は range_min と同じ"]
    }
    */
    const T& 区間最小(std::size_t l, std::size_t r) const {
        return range_min(l, r);
    }

    /*
    {
      "責務": { "size": "構築した列の大きさを返す" },
      "処理": ["段 0（元の列）の大きさを返す"],
      "引数": {},
      "戻り値": { "n": "列の要素数（1 以上）" },
      "副作用": {},
      "エラー": {},
      "補足": []
    }
    */
    std::size_t size() const {
        return levels_.front().size();
    }

private:
    // levels_[k][i] は、位置 i から長さ 2^k の区間の最小値
    std::vector<std::vector<T>> levels_;
    // log_table_[i] は floor(log2(i))。区間の長さから段を求めるために使う
    std::vector<std::size_t> log_table_;
};

/*
{
  "責務": { "構築": "値の列から sparse_table を作る日本語の別名" },
  "処理": ["sparse_table<T>(values) を作って返す"],
  "引数": {
    "values": "区間最小を問い合わせる元の列（空は不可）"
  },
  "戻り値": { "table": "区間最小を問い合わせられる sparse_table" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "values が空" },
  "補足": ["sparse_table<T>(values) と同じ結果。計算量は O(n log n)"]
}
*/
template <typename T>
inline sparse_table<T> 構築(const std::vector<T>& values) {
    return sparse_table<T>(values);
}

}  // namespace jp_sparse_table
