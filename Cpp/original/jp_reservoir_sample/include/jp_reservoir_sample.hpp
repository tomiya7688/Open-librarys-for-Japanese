#pragma once

#include <cstddef>
#include <cstdint>
#include <limits>
#include <random>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_reservoir_sample {

namespace detail {

/*
{
  "責務": { "uniform_below": "0 以上 n 未満の一様な整数を、乱数生成器から作る" },
  "処理": [
    "2^64 を n で割った余りを求め、棄却する出力の範囲を決める",
    "範囲を超える出力が出た場合は、乱数を取り直す（棄却法）",
    "採用した出力を n で割った余りを返す"
  ],
  "引数": {
    "gen": "乱数生成器。呼び出すたびに内部の状態が進む",
    "n": "上限（この値は含まない）。1 以上であること"
  },
  "戻り値": { "value": "0 以上 n 未満の一様な整数" },
  "副作用": { "gen": "乱数の内部状態を進める" },
  "エラー": {},
  "補足": [
    "剰余だけを使うと小さい値がわずかに出やすいため、棄却法で偏りをなくす",
    "std::uniform_int_distribution は実装ごとに結果が違うため使わない（同じ種で同じ標本を得るため）"
  ]
}
*/
inline std::uint64_t uniform_below(std::mt19937_64 &gen, std::uint64_t n) {
  // 64 ビットの最大値
  const std::uint64_t max_value = std::numeric_limits<std::uint64_t>::max();
  // 2^64 を n で割った余り。採用範囲の大きさ（2^64 - rem）が n の倍数になる
  const std::uint64_t rem = (max_value % n + 1) % n;
  // この値より大きい出力は捨てる
  const std::uint64_t reject_from = max_value - rem;

  std::uint64_t r = 0;
  do {
    // 乱数を 1 つ取り出す
    r = gen();
  } while (r > reject_from);

  return r % n;
}

}  // namespace detail

/*
{
  "責務": { "reservoir_sampler": "一度しか読めない列から、一様な確率で k 件の標本を保つ（Vitter のアルゴリズム R）" },
  "フィールド": {
    "k_": "標本の大きさ。1 以上",
    "seen_": "これまでに offer された件数",
    "sample_": "現在の標本。最大で k_ 件",
    "gen_": "乱数生成器（std::mt19937_64）。コンストラクタで seed から作る"
  },
  "処理": [
    "k と seed を受け取り、標本を空で作る",
    "offer のたびに件数を 1 増やす",
    "標本が k 件未満なら、要素をそのまま追加する",
    "標本が満杯なら、1 から件数までの一様な整数 j を選ぶ",
    "j が k 未満なら、標本の j 番目の要素を新しい要素で置き換える"
  ],
  "補足": [
    "列の全体を保存しない。使うのは標本と件数と乱数生成器だけ",
    "同じ k・同じ seed・同じ入力列なら、同じ標本になる"
  ]
}
*/
template <typename T>
class reservoir_sampler {
 public:
  /*
  {
    "責務": { "reservoir_sampler": "標本の大きさ k と乱数の種から、空の標本を作る" },
    "処理": [
      "k が 0 なら std::invalid_argument を投げる",
      "乱数生成器を seed で初期化する",
      "件数を 0、標本を空にする"
    ],
    "引数": {
      "k": "標本の大きさ。1 以上であること",
      "seed": "乱数生成器の種。同じ値なら同じ標本になる"
    },
    "戻り値": [],
    "副作用": {},
    "エラー": {
      "std::invalid_argument": "k が 0 のとき"
    },
    "補足": ["k が大きくても、最初に標本の領域を確保しない（必要になったときだけ伸ばす）"]
  }
  */
  reservoir_sampler(std::size_t k, std::uint64_t seed)
      : k_(k), sample_(), gen_(seed) {
    // k が 0 のときは標本の意味がないため、例外にする
    if (k_ == 0) {
      throw std::invalid_argument("reservoir_sampler: k は 1 以上である必要があります");
    }
  }

  /*
  {
    "責務": { "offer": "列から要素を 1 件受け取り、標本に入れるかどうかを決める" },
    "処理": [
      "件数を 1 増やす",
      "標本に空きがあれば、要素を末尾に追加して終える",
      "1 から件数までの一様な整数 j を選ぶ",
      "j が k 未満なら、標本の j 番目を要素で置き換える"
    ],
    "引数": {
      "item": "列から読んだ要素。標本に入る場合はコピーまたは移動される"
    },
    "戻り値": [],
    "副作用": {
      "標本": "要素を追加するか、一つを置き換える",
      "件数": "1 増える",
      "乱数生成器": "乱数の状態が進む"
    },
    "エラー": {},
    "補足": ["件数が k 以下の間は、乱数を使わない"]
  }
  */
  void offer(T item) {
    // 今回の要素を含めた件数（1 から始まる）
    ++seen_;

    // 標本に空きがあるうちは、無条件で入れる
    if (sample_.size() < k_) {
      sample_.push_back(std::move(item));
      return;
    }

    // 0 以上 seen_ 未満の一様な整数。k 未満なら、その位置を置き換える
    const std::uint64_t j = detail::uniform_below(gen_, seen_);
    if (j < static_cast<std::uint64_t>(k_)) {
      sample_[static_cast<std::size_t>(j)] = std::move(item);
    }
  }

  /*
  {
    "責務": { "sample": "現在の標本を、読み取り専用で返す" },
    "処理": ["内部の標本への参照を返す"],
    "引数": {},
    "戻り値": {
      "sample": "現在の標本。件数が k 以下なら全要素、k を超えたら k 件"
    },
    "副作用": {},
    "エラー": {},
    "補足": ["返した参照は、次に offer を呼ぶと内容が変わることがある"]
  }
  */
  const std::vector<T> &sample() const noexcept { return sample_; }

 private:
  // 標本の大きさ（1 以上）
  std::size_t k_;
  // これまでに offer された件数
  std::uint64_t seen_ = 0;
  // 現在の標本。最大で k_ 件
  std::vector<T> sample_;
  // 乱数生成器。seed から決まる列を使う
  std::mt19937_64 gen_;
};

}  // namespace jp_reservoir_sample
