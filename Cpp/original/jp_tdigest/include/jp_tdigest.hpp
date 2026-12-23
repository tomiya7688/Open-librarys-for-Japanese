#ifndef OLJ_JP_TDIGEST_HPP
#define OLJ_JP_TDIGEST_HPP

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_tdigest {

namespace detail {

// 円周率（スケール関数の係数に使う）
constexpr double kPi = 3.14159265358979323846;

/*
{
  "責務": { "Centroid": "要約の1つの重心（平均値と重み）を表す" },
  "フィールド": {
    "mean": "この重心に含まれる値の平均",
    "weight": "この重心が代表する値の個数（重み）。1 以上"
  },
  "補足": ["生の値は重み 1 の重心として扱う"]
}
*/
struct Centroid {
    double mean;
    double weight;
};

}  // namespace detail

/*
{
  "責務": { "tdigest": "数値の列を少数の重心へ要約し、分位点を近似して返す" },
  "フィールド": {
    "compression_": "圧縮度。重心の数の目安を決める（1 以上）",
    "buffer_limit_": "未マージの値がこの数以上になったらマージする閾値",
    "centroids_": "マージ済みの重心の列（平均値の昇順）",
    "buffer_": "まだマージしていない値の列（各値の重みは 1）",
    "total_": "追加された値の総数",
    "min_": "追加された値の最小値（total_ が 0 の間は未定義）",
    "max_": "追加された値の最大値（total_ が 0 の間は未定義）"
  },
  "処理": [
    "コンストラクタで compression を検証して保持する",
    "add で値を検証し buffer_ へ積む",
    "buffer_ が閾値に達したら flush でマージして重心の数を抑える",
    "quantile で重心の中心位置を使い、前後の重心の間を線形補間して分位点を求める"
  ],
  "補足": [
    "centroids_ と buffer_ は mutable。quantile（const）の中で未マージ分を畳み込むため",
    "同じ tdigest を複数のスレッドから同時に使う場合は、外側で排他制御が必要",
    "所有権は std::vector だけで管理し、生ポインタや手動のメモリ管理は使わない"
  ]
}
*/
class tdigest {
public:
    /*
    {
      "責務": { "tdigest": "圧縮度を指定して空の要約を作る" },
      "処理": [
        "compression が有限で 1 以上か検証する",
        "フィールドを初期化し、未マージの値の閾値を決める"
      ],
      "引数": { "compression": "圧縮度。大きいほど重心が増えて精度が上がる。既定値は 100" },
      "戻り値": [],
      "エラー": { "std::invalid_argument": "compression が 1 未満、または NaN・無限大" },
      "補足": ["重心の数は compression に比例し、概ね compression 個程度に抑えられる"]
    }
    */
    explicit tdigest(double compression = 100.0)
        : compression_(compression), buffer_limit_(5.0 * compression + 64.0) {
        // 圧縮度が不正なら要約を作らせない
        if (!std::isfinite(compression) || compression < 1.0) {
            throw std::invalid_argument("jp_tdigest: compression は 1 以上の有限の値である必要があります");
        }
    }

    /*
    {
      "責務": { "add": "値を1つ追加して要約に取り込む" },
      "処理": [
        "value が有限の値か検証する",
        "buffer_ に値を積み、total_ を増やす",
        "最小値と最大値を更新する",
        "buffer_ が閾値に達したら flush でマージする"
      ],
      "引数": { "value": "追加する値（有限の実数）" },
      "戻り値": [],
      "副作用": {
        "buffer_": "値が末尾に積まれる",
        "centroids_": "閾値に達したときだけマージされて更新される"
      },
      "エラー": { "std::invalid_argument": "value が NaN または無限大" },
      "補足": ["NaN と無限大は平均の計算を壊すため受け付けない"]
    }
    */
    void add(double value) {
        // 壊れた値は要約の計算を汚すため拒否する
        if (!std::isfinite(value)) {
            throw std::invalid_argument("jp_tdigest: value は有限の値である必要があります");
        }
        buffer_.push_back(value);
        // 最小値と最大値を、最初の値のときは直接設定する
        if (total_ == 0) {
            min_ = value;
            max_ = value;
        } else {
            min_ = std::min(min_, value);
            max_ = std::max(max_, value);
        }
        ++total_;
        // 閾値に達したら未マージの値をまとめて取り込む
        if (static_cast<double>(buffer_.size()) >= buffer_limit_) {
            flush();
        }
    }

    /*
    {
      "責務": { "quantile": "分位点 q の近似値を返す" },
      "処理": [
        "q が 0.0 から 1.0 の範囲か検証する",
        "値が1つも無ければ例外を投げる",
        "未マージの値があればマージする",
        "q が 0 または 1 なら最小値または最大値を返す",
        "重心の中心位置の間を線形補間して値を求める"
      ],
      "引数": { "q": "求める分位点（0.0 以上 1.0 以下）" },
      "戻り値": { "value": "分位点 q の近似値" },
      "副作用": {
        "buffer_": "未マージの値が空になる（要約の内容は変わらない）",
        "centroids_": "未マージの値を畳み込んで更新される"
      },
      "エラー": {
        "std::invalid_argument": "q が 0.0 から 1.0 の外、または NaN",
        "std::logic_error": "値が1つも追加されていない"
      },
      "補足": [
        "中央付近の精度が高く、両端は重心が小さいため比較的精度が高い",
        "真の分位点との誤差は、データの分布と compression に依存する"
      ]
    }
    */
    double quantile(double q) const {
        // 範囲外または NaN の q は拒否する（NaN は比較が偽になるので否定形で判定する）
        if (!(q >= 0.0 && q <= 1.0)) {
            throw std::invalid_argument("jp_tdigest: q は 0.0 以上 1.0 以下である必要があります");
        }
        if (total_ == 0) {
            throw std::logic_error("jp_tdigest: 値が無いため分位点を求められません");
        }
        // 未マージの値を取り込んでから計算する
        flush();
        // 両端は記録した最小値と最大値をそのまま返す
        if (q <= 0.0) {
            return min_;
        }
        if (q >= 1.0) {
            return max_;
        }
        const double n = static_cast<double>(total_);
        const double t = q * n;

        // 先頭の重心より前は、最小値から先頭の重心の平均へ線形補間する
        const double first_x = centroids_.front().weight / 2.0;
        if (t < first_x) {
            return min_ + (centroids_.front().mean - min_) * (t / first_x);
        }

        // 各重心の中心位置 x_i = 直前までの重みの合計 + 自身の重み / 2 を順に見る
        double left = 0.0;
        for (std::size_t i = 0; i + 1 < centroids_.size(); ++i) {
            const detail::Centroid& cur = centroids_[i];
            const detail::Centroid& next = centroids_[i + 1];
            const double x_cur = left + cur.weight / 2.0;
            left += cur.weight;
            const double x_next = left + next.weight / 2.0;
            // t が2つの中心位置の間に入れば、その2つの平均の間を線形補間する
            if (t < x_next) {
                const double frac = (t - x_cur) / (x_next - x_cur);
                return cur.mean + (next.mean - cur.mean) * frac;
            }
        }

        // 末尾の重心より後は、末尾の重心の平均から最大値へ線形補間する
        const double last_x = n - centroids_.back().weight / 2.0;
        const double frac = (t - last_x) / (n - last_x);
        return centroids_.back().mean + (max_ - centroids_.back().mean) * frac;
    }

    /*
    {
      "責務": { "count": "これまでに追加された値の総数を返す" },
      "処理": ["total_ をそのまま返す"],
      "引数": {},
      "戻り値": { "count": "追加された値の総数（重みの合計）" },
      "補足": ["値を取り込んでも、この数は変わらない"]
    }
    */
    std::size_t count() const noexcept {
        return total_;
    }

    /*
    {
      "責務": { "centroid_count": "マージ後の重心の数を返す" },
      "処理": ["未マージの値があれば取り込む", "centroids_ の大きさを返す"],
      "引数": {},
      "戻り値": { "count": "マージ後の重心の数。compression に比例し、概ね compression 個程度" },
      "副作用": {
        "buffer_": "未マージの値が空になる",
        "centroids_": "未マージの値を畳み込んで更新される"
      },
      "補足": ["主に要約のサイズを確認するために使う"]
    }
    */
    std::size_t centroid_count() const {
        flush();
        return centroids_.size();
    }

private:
    /*
    {
      "責務": { "scale_k": "累積の割合 q をスケール関数 k の値へ写す（Dunning & Ertl の k1 を使う）" },
      "処理": [
        "q から 2q - 1 を作り、[-1, 1] に丸める（浮動小数点の誤差対策）",
        "k = compression_ / (2π) * asin(2q - 1) を計算する"
      ],
      "引数": { "q": "累積の割合（0.0 から 1.0）" },
      "戻り値": { "k": "スケール関数の値。隣接する2つの重心を1つにまとめてよいかは、この差が 1 以下かで判定する" },
      "補足": [
        "k1 は両端で急に変化するため、端の重心は小さく、中央の重心は大きくなる",
        "compression_ を使うため、引数は q の1つだけにしている"
      ]
    }
    */
    double scale_k(double q) const {
        // asin の引数は [-1, 1] に収める（丸め誤差の対策）
        const double x = std::min(1.0, std::max(-1.0, 2.0 * q - 1.0));
        return compression_ / (2.0 * detail::kPi) * std::asin(x);
    }

    /*
    {
      "責務": { "flush": "未マージの値を既存の重心と合わせて、スケール関数の幅に従いマージする" },
      "処理": [
        "buffer_ が空なら何もしない",
        "既存の重心と未マージの値（重み 1）を1つの列にまとめる",
        "平均値の昇順に並べる",
        "隣り合う重心を、k の差が 1 以下の間は1つにまとめる",
        "結果を centroids_ へ戻し、buffer_ を空にする"
      ],
      "引数": {},
      "戻り値": [],
      "副作用": {
        "buffer_": "空になる",
        "centroids_": "マージ後の重心の列へ置き換わる"
      },
      "補足": [
        "端の重心は小さく、中央の重心は大きくなるようにマージする",
        "total_ は add で既に増えているため、ここでは使うだけ"
      ]
    }
    */
    void flush() const {
        // 未マージの値が無ければ何もしない
        if (buffer_.empty()) {
            return;
        }

        // 既存の重心と未マージの値を1つの列にまとめる
        std::vector<detail::Centroid> all;
        all.reserve(centroids_.size() + buffer_.size());
        all.insert(all.end(), centroids_.begin(), centroids_.end());
        for (double v : buffer_) {
            all.push_back(detail::Centroid{v, 1.0});
        }
        buffer_.clear();

        // 平均値の昇順に並べ、隣り合う重心だけをまとめられるようにする
        std::sort(all.begin(), all.end(), [](const detail::Centroid& a, const detail::Centroid& b) {
            return a.mean < b.mean;
        });

        // 先頭から順に、直前の重心へ次の重心を取り込めるか判定する
        std::vector<detail::Centroid> merged;
        merged.reserve(all.size());
        const double n = static_cast<double>(total_);
        // merged.back() より前にある重みの合計
        double left = 0.0;
        for (const detail::Centroid& c : all) {
            if (merged.empty()) {
                merged.push_back(c);
                continue;
            }
            detail::Centroid& back = merged.back();
            const double proposed = back.weight + c.weight;
            // 取り込んだ後の範囲が [q_lo, q_hi] になる
            const double q_lo = left / n;
            const double q_hi = (left + proposed) / n;
            if (scale_k(q_hi) - scale_k(q_lo) <= 1.0) {
                // 平均値を重みつきで更新して1つにまとめる
                back.mean += (c.mean - back.mean) * (c.weight / proposed);
                back.weight = proposed;
            } else {
                // 範囲を超えるので、直前の重心を確定して新しい重心を始める
                left += back.weight;
                merged.push_back(c);
            }
        }
        centroids_ = std::move(merged);
    }

    // 圧縮度（1 以上）
    double compression_;
    // 未マージの値がこの数以上になったらマージする閾値
    double buffer_limit_;
    // マージ済みの重心の列（平均値の昇順）
    mutable std::vector<detail::Centroid> centroids_;
    // まだマージしていない値の列
    mutable std::vector<double> buffer_;
    // 追加された値の総数
    std::size_t total_ = 0;
    // 追加された値の最小値
    double min_ = 0.0;
    // 追加された値の最大値
    double max_ = 0.0;
};

}  // namespace jp_tdigest

#endif  // OLJ_JP_TDIGEST_HPP
