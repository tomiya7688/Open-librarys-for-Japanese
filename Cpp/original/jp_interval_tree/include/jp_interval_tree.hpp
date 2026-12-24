#ifndef JP_INTERVAL_TREE_HPP
#define JP_INTERVAL_TREE_HPP

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_interval_tree {

// 部分木が空であることを表す最大 hi の初期値
constexpr std::int64_t kNoHi = std::numeric_limits<std::int64_t>::min();

/*
{
  "責務": { "interval_tree": "半開区間 [lo, hi) の集合を静的な区間木として保持し、点と区間の重なりを問い合わせる" },
  "フィールド": {
    "items_": "lo の昇順（同じ lo は番号の昇順）に並べた区間の配列",
    "max_hi_": "items_ と同じ添字で、その添字を根とする部分木（区間 [l, r)）の hi の最大値"
  },
  "処理": [
    "コンストラクタで lo < hi を検証し、lo の昇順に並べる",
    "並べた配列の中点を根とする暗黙の平衡二分木として、部分木ごとの最大 hi を求める",
    "問い合わせは最大 hi による枝刈りと lo による枝刈りをしながら走査する",
    "結果は元の番号の昇順に整えて返す"
  ],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "構築後は変更しない（静的）",
    "木の節点は別に持たず、配列の中点の添字で部分木を表す"
  ]
}
*/
class interval_tree {
public:
    // 半開区間 [first, second) を表す型
    using interval = std::pair<std::int64_t, std::int64_t>;

    /*
    {
      "責務": { "interval_tree": "区間の列から静的な区間木を構築する" },
      "処理": [
        "各区間が lo < hi を満たすか検証し、満たさなければ例外を投げる",
        "lo の昇順（同じ lo は番号の昇順）に並べる",
        "並べた配列の上に、各部分木の最大 hi を求める"
      ],
      "引数": {
        "intervals": "半開区間 [lo, hi) の列。添字がそのまま区間の番号（0 始まり）になる"
      },
      "戻り値": {},
      "副作用": {},
      "エラー": {
        "std::invalid_argument": "lo < hi でない区間が含まれる"
      },
      "補足": ["空の列も受け付け、どの問い合わせも空の結果を返す"]
    }
    */
    explicit interval_tree(const std::vector<interval>& intervals) {
        items_.reserve(intervals.size());
        for (std::size_t i = 0; i < intervals.size(); ++i) {
            // 空や逆向きの区間は点を含まないので、構築時に拒否する
            if (intervals[i].first >= intervals[i].second) {
                throw std::invalid_argument("区間は lo < hi でなければなりません");
            }
            items_.push_back(entry{intervals[i].first, intervals[i].second, i});
        }

        // lo の昇順に並べ、同じ lo は番号の昇順にして結果を決まった形にする
        std::sort(items_.begin(), items_.end(), [](const entry& a, const entry& b) {
            if (a.lo != b.lo) {
                return a.lo < b.lo;
            }
            return a.id < b.id;
        });

        max_hi_.assign(items_.size(), kNoHi);
        if (!items_.empty()) {
            // 根から部分木の最大 hi を埋める（戻り値は根の部分木の最大 hi）
            static_cast<void>(build(0, items_.size()));
        }
    }

    /*
    {
      "責務": { "query_point": "x を含む（lo <= x < hi）区間の番号を昇順で返す" },
      "処理": [
        "根から順に、部分木の最大 hi が x 以下なら部分木ごと捨てる",
        "中点の lo が x より大きければ右側は全て対象外なので打ち切る",
        "中点の区間が x を含めば番号を集める",
        "集めた番号を昇順に整える"
      ],
      "引数": {
        "x": "問い合わせる点。hi は含まないので x == hi の区間は対象外"
      },
      "戻り値": {
        "ids": "x を含む区間の番号（0 始まり）の昇順の列。該当が無ければ空"
      },
      "副作用": {},
      "エラー": {},
      "補足": ["計算量は区間数 n に対し、出力数を加えた対数に近い程度"]
    }
    */
    std::vector<std::size_t> query_point(std::int64_t x) const {
        std::vector<std::size_t> out;
        collect_point(0, items_.size(), x, out);
        std::sort(out.begin(), out.end());
        return out;
    }

    /*
    {
      "責務": { "query_overlap": "半開区間 [lo, hi) と重なる区間の番号を昇順で返す" },
      "処理": [
        "根から順に、部分木の最大 hi が lo 以下なら部分木ごと捨てる",
        "中点の lo が hi 以上なら右側は全て対象外なので打ち切る",
        "中点の区間が [lo, hi) と重なれば番号を集める",
        "集めた番号を昇順に整える"
      ],
      "引数": {
        "lo": "問い合わせ区間の始まり（含む）",
        "hi": "問い合わせ区間の終わり（含まない）"
      },
      "戻り値": {
        "ids": "[lo, hi) と重なる区間の番号（0 始まり）の昇順の列。該当が無ければ空"
      },
      "副作用": {},
      "エラー": {
        "std::invalid_argument": "lo < hi でない問い合わせ区間が渡された"
      },
      "補足": ["端点だけが接する区間（例: [3, 5) と [1, 3)）は重ならないとみなす"]
    }
    */
    std::vector<std::size_t> query_overlap(std::int64_t lo, std::int64_t hi) const {
        if (lo >= hi) {
            throw std::invalid_argument("問い合わせ区間は lo < hi でなければなりません");
        }
        std::vector<std::size_t> out;
        collect_overlap(0, items_.size(), lo, hi, out);
        std::sort(out.begin(), out.end());
        return out;
    }

private:
    // 並べ替えた区間と、元の番号を組にした要素
    struct entry {
        // 区間の始まり（含む）
        std::int64_t lo;
        // 区間の終わり（含まない）
        std::int64_t hi;
        // 構築に渡した列での番号（0 始まり）
        std::size_t id;
    };

    /*
    {
      "責務": { "build": "区間 [left, right) を部分木とみなし、各節点の部分木の最大 hi を埋める" },
      "処理": [
        "範囲の中点を根とし、左右の範囲を再帰で埋める",
        "根の hi と左右の部分木の最大 hi の最大値を、中点の添字に保存する",
        "部分木の最大 hi を親へ返す"
      ],
      "引数": {
        "left": "範囲の始まり（含む）",
        "right": "範囲の終わり（含まない）"
      },
      "戻り値": {
        "max_hi": "範囲の最大 hi。範囲が空なら kNoHi"
      },
      "副作用": { "max_hi_": "中点の添字に部分木の最大 hi を書き込む" },
      "エラー": {},
      "補足": ["中点は left + (right - left) / 2 で、問い合わせ側の走査と同じ規則にする"]
    }
    */
    std::int64_t build(std::size_t left, std::size_t right) {
        if (left >= right) {
            return kNoHi;
        }
        const std::size_t mid = left + (right - left) / 2;
        // 根の区間の hi を初期値にする
        std::int64_t best = items_[mid].hi;
        // 左の部分木の最大 hi
        best = std::max(best, build(left, mid));
        // 右の部分木の最大 hi
        best = std::max(best, build(mid + 1, right));
        max_hi_[mid] = best;
        return best;
    }

    /*
    {
      "責務": { "collect_point": "範囲 [left, right) の中で x を含む区間の番号を out へ追加する" },
      "処理": [
        "範囲の中点の部分木の最大 hi が x 以下なら何もしない",
        "左の部分木を先に調べる",
        "中点の lo が x より大きければ右側は全て対象外なので戻る",
        "中点の区間が x を含めば out へ番号を追加する",
        "右の部分木を調べる"
      ],
      "引数": {
        "left": "走査する範囲の始まり（含む）",
        "right": "走査する範囲の終わり（含まない）",
        "x": "問い合わせる点",
        "out": "見つかった番号を追加する列（並びは呼び出し側で整える）"
      },
      "戻り値": [],
      "副作用": { "out": "x を含む区間の番号を追加する" },
      "エラー": {},
      "補足": ["items_ は lo の昇順なので、右側の lo は中点の lo 以上になる"]
    }
    */
    void collect_point(std::size_t left, std::size_t right, std::int64_t x,
                       std::vector<std::size_t>& out) const {
        if (left >= right) {
            return;
        }
        const std::size_t mid = left + (right - left) / 2;
        // 部分木の全区間の hi が x 以下なら、x を含む区間は無い
        if (max_hi_[mid] <= x) {
            return;
        }
        collect_point(left, mid, x, out);
        const entry& e = items_[mid];
        // 右側の lo は e.lo 以上なので、e.lo > x なら右側も対象外
        if (e.lo > x) {
            return;
        }
        if (x < e.hi) {
            out.push_back(e.id);
        }
        collect_point(mid + 1, right, x, out);
    }

    /*
    {
      "責務": { "collect_overlap": "範囲 [left, right) の中で [lo, hi) と重なる区間の番号を out へ追加する" },
      "処理": [
        "範囲の中点の部分木の最大 hi が lo 以下なら何もしない",
        "左の部分木を先に調べる",
        "中点の lo が hi 以上なら右側は全て対象外なので戻る",
        "中点の区間が [lo, hi) と重なれば out へ番号を追加する",
        "右の部分木を調べる"
      ],
      "引数": {
        "left": "走査する範囲の始まり（含む）",
        "right": "走査する範囲の終わり（含まない）",
        "lo": "問い合わせ区間の始まり（含む）",
        "hi": "問い合わせ区間の終わり（含まない）",
        "out": "見つかった番号を追加する列（並びは呼び出し側で整える）"
      },
      "戻り値": [],
      "副作用": { "out": "[lo, hi) と重なる区間の番号を追加する" },
      "エラー": {},
      "補足": ["区間 [e.lo, e.hi) が [lo, hi) と重なる条件は e.lo < hi かつ e.hi > lo"]
    }
    */
    void collect_overlap(std::size_t left, std::size_t right, std::int64_t lo, std::int64_t hi,
                         std::vector<std::size_t>& out) const {
        if (left >= right) {
            return;
        }
        const std::size_t mid = left + (right - left) / 2;
        // 部分木の全区間の hi が lo 以下なら、重なる区間は無い
        if (max_hi_[mid] <= lo) {
            return;
        }
        collect_overlap(left, mid, lo, hi, out);
        const entry& e = items_[mid];
        // 右側の lo は e.lo 以上なので、e.lo >= hi なら右側も対象外
        if (e.lo >= hi) {
            return;
        }
        if (e.hi > lo) {
            out.push_back(e.id);
        }
        collect_overlap(mid + 1, right, lo, hi, out);
    }

    // lo の昇順に並べた区間の配列
    std::vector<entry> items_;
    // items_ と同じ添字で、その添字を根とする部分木の最大 hi
    std::vector<std::int64_t> max_hi_;
};

/*
{
  "責務": { "区間木": "半開区間の列から interval_tree を作る（日本語の別名）" },
  "処理": ["interval_tree のコンストラクタへ渡す"],
  "引数": {
    "intervals": "半開区間 [lo, hi) の列"
  },
  "戻り値": { "tree": "構築した区間木" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "lo < hi でない区間が含まれる"
  },
  "補足": ["interval_tree(intervals) と同じ結果になる"]
}
*/
inline interval_tree 区間木(const std::vector<std::pair<std::int64_t, std::int64_t>>& intervals) {
    return interval_tree(intervals);
}

/*
{
  "責務": { "点を含む区間": "区間木から x を含む区間の番号を求める（日本語の別名）" },
  "処理": ["tree の query_point を呼ぶ"],
  "引数": {
    "tree": "問い合わせる区間木",
    "x": "問い合わせる点"
  },
  "戻り値": { "ids": "x を含む区間の番号の昇順の列" },
  "副作用": {},
  "エラー": {},
  "補足": ["tree.query_point(x) と同じ結果になる"]
}
*/
inline std::vector<std::size_t> 点を含む区間(const interval_tree& tree, std::int64_t x) {
    return tree.query_point(x);
}

/*
{
  "責務": { "重なる区間": "区間木から [lo, hi) と重なる区間の番号を求める（日本語の別名）" },
  "処理": ["tree の query_overlap を呼ぶ"],
  "引数": {
    "tree": "問い合わせる区間木",
    "lo": "問い合わせ区間の始まり（含む）",
    "hi": "問い合わせ区間の終わり（含まない）"
  },
  "戻り値": { "ids": "[lo, hi) と重なる区間の番号の昇順の列" },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "lo < hi でない問い合わせ区間が渡された"
  },
  "補足": ["tree.query_overlap(lo, hi) と同じ結果になる"]
}
*/
inline std::vector<std::size_t> 重なる区間(const interval_tree& tree, std::int64_t lo, std::int64_t hi) {
    return tree.query_overlap(lo, hi);
}

}  // namespace jp_interval_tree

#endif  // JP_INTERVAL_TREE_HPP
