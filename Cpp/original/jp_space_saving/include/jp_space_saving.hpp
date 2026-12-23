#pragma once

#include <algorithm>
#include <cstddef>
#include <map>
#include <set>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_space_saving {

/*
{
  "責務": { "space_saving": "Space-Saving 法で、頻出上位の要素を固定の容量で近似して数える" },
  "フィールド": {
    "capacity_": "保持できる要素の上限数（1 以上）",
    "counts_": "要素ごとの推定出現回数。要素を探すために使う",
    "order_": "(推定回数, 要素) の順序集合。最小の要素を素早く取り出すために使う"
  },
  "処理": [
    "容量が 1 以上かを検査する",
    "add で要素の推定回数を更新し、上限を超えるときは最小の要素を置き換える",
    "top と count で推定値を返す"
  ],
  "補足": [
    "推定値は真の出現回数以上になる（過大推定のみ）",
    "同点の並び順は要素の比較演算子で決める（再現可能にするため）",
    "要素の型 T は、コピー可能で operator< が使えること"
  ]
}
*/
template <typename T>
class space_saving {
 public:
  /*
  {
    "責務": { "space_saving": "容量を指定して、空の集計器を作る" },
    "処理": ["容量が 0 なら例外を投げる", "容量を保存する"],
    "引数": { "capacity": "保持できる要素の上限数。1 以上" },
    "戻り値": [],
    "副作用": {},
    "エラー": { "std::invalid_argument": "capacity が 0 のとき" },
    "補足": []
  }
  */
  explicit space_saving(std::size_t capacity) : capacity_(capacity) {
    // 容量 0 では 1 件も保持できないため、例外で拒否する
    if (capacity_ == 0) {
      throw std::invalid_argument("jp_space_saving: capacity must be 1 or more");
    }
  }

  /*
  {
    "責務": { "add": "要素を 1 件追加し、その推定出現回数を 1 増やす" },
    "処理": [
      "登録済みの要素なら、順序集合の古い値を外して推定回数を 1 増やす",
      "未登録で容量に空きがあれば、推定回数 1 で登録する",
      "容量が満杯なら、推定回数が最小の要素（同点は比較演算子で小さい方）を外し、その回数 + 1 で新しい要素を登録する"
    ],
    "引数": { "item": "追加する要素" },
    "戻り値": [],
    "副作用": { "counts_・order_": "要素の登録と推定回数を更新する" },
    "エラー": {},
    "補足": ["置き換えた要素の回数は、新しい要素の推定回数に引き継がれる（過大推定になる理由）"]
  }
  */
  void add(const T& item) {
    // 登録済みかどうかを先に調べる
    auto found = counts_.find(item);
    if (found != counts_.end()) {
      // 順序集合の古い (回数, 要素) を外してから、回数を 1 増やして入れ直す
      order_.erase(std::make_pair(found->second, item));
      ++found->second;
      order_.insert(std::make_pair(found->second, item));
      return;
    }
    // 容量に空きがあれば、そのまま新しい要素として登録する
    if (counts_.size() < capacity_) {
      counts_.emplace(item, std::size_t{1});
      order_.emplace(std::size_t{1}, item);
      return;
    }
    // 満杯のときは、順序集合の先頭（最小の回数、同点は小さい要素）を置き換える
    auto min_it = order_.begin();
    const std::size_t min_count = min_it->first;
    // 置き換えで外す要素は、削除の前にコピーしておく
    const T evicted = min_it->second;
    order_.erase(min_it);
    counts_.erase(evicted);
    // 外した要素の回数 + 1 を、新しい要素の推定回数にする
    counts_.emplace(item, min_count + 1);
    order_.emplace(min_count + 1, item);
  }

  /*
  {
    "責務": { "top": "推定出現回数の多い順に、上位 k 件を返す" },
    "処理": [
      "全要素を (要素, 推定回数) の列にコピーする",
      "推定回数の降順、同点は要素の昇順で並べる",
      "先頭から k 件（登録数が少なければ全件）を返す"
    ],
    "引数": { "k": "返す件数。0 なら空の列を返す" },
    "戻り値": { "result": "(要素, 推定回数) の列。並びは回数の降順、同点は要素の昇順" },
    "副作用": {},
    "エラー": {},
    "補足": ["計算量は登録数を n として O(n log n)。登録数は容量までしか増えない"]
  }
  */
  std::vector<std::pair<T, std::size_t>> top(std::size_t k) const {
    // 要素と推定回数の組を作り直して並べる（内部の状態は変えない）
    std::vector<std::pair<T, std::size_t>> all(counts_.begin(), counts_.end());
    std::sort(all.begin(), all.end(),
              [](const std::pair<T, std::size_t>& a, const std::pair<T, std::size_t>& b) {
                // 回数が違えば、回数の多い方を先にする
                if (a.second != b.second) {
                  return a.second > b.second;
                }
                // 同点は、要素の比較演算子で小さい方を先にする
                return a.first < b.first;
              });
    // 上位 k 件より後ろを捨てる
    if (all.size() > k) {
      all.resize(k);
    }
    return all;
  }

  /*
  {
    "責務": { "count": "要素の推定出現回数を返す" },
    "処理": ["登録済みなら、その推定回数を返す", "未登録なら 0 を返す"],
    "引数": { "item": "調べる要素" },
    "戻り値": { "count": "推定出現回数。未登録なら 0" },
    "副作用": {},
    "エラー": {},
    "補足": ["登録済みの要素の推定値は真の出現回数以上になる", "容量から外れた要素は 0 になる"]
  }
  */
  std::size_t count(const T& item) const {
    // 登録の有無を調べ、あれば推定回数を返す
    auto found = counts_.find(item);
    if (found == counts_.end()) {
      return 0;
    }
    return found->second;
  }

 private:
  // 保持できる要素の上限数（1 以上）
  std::size_t capacity_;
  // 要素から推定回数への対応。要素の探索に使う
  std::map<T, std::size_t> counts_;
  // (推定回数, 要素) の順序集合。先頭が最小の要素になる
  std::set<std::pair<std::size_t, T>> order_;
};

}  // namespace jp_space_saving
