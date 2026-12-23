#pragma once

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_hyperloglog {

namespace detail {

/*
{
  "責務": { "fnv1a64": "バイト列の FNV-1a 64 ビット版のハッシュ値を計算する" },
  "処理": [
    "オフセット基準値 0xcbf29ce484222325 で初期化する",
    "各バイトを XOR してから、素数 0x100000001b3 を掛ける",
    "全バイトを処理した後の値を返す"
  ],
  "引数": { "bytes": "ハッシュする UTF-8 のバイト列" },
  "戻り値": { "hash": "64 ビットのハッシュ値" },
  "副作用": {},
  "エラー": {},
  "補足": ["空のバイト列のハッシュは、オフセット基準値そのものになる"]
}
*/
inline std::uint64_t fnv1a64(std::string_view bytes) {
  // FNV-1a のオフセット基準値
  std::uint64_t hash = 0xcbf29ce484222325ULL;
  for (char c : bytes) {
    // 符号なしのバイトとして XOR する（符号拡張を防ぐ）
    hash ^= static_cast<std::uint64_t>(static_cast<unsigned char>(c));
    // FNV の素数を掛ける（64 ビットの自然な溢れを使う）
    hash *= 0x100000001b3ULL;
  }
  return hash;
}

/*
{
  "責務": { "mix64": "FNV-1a の結果の全ビットを攪拌し、上位ビットと下位ビットの偏りを減らす" },
  "処理": [
    "値を右に 33 ビットずらして XOR する",
    "定数を掛けて、再び右にずらして XOR する",
    "同じ手順をもう一度行い、最後に右にずらして XOR する"
  ],
  "引数": { "x": "FNV-1a で得たハッシュ値" },
  "戻り値": { "mixed": "攪拌後の 64 ビットの値" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "FNV-1a は似た文字列の上位ビットがほぼ同じになるため、この攪拌を挟む",
    "同じ入力には常に同じ値を返す"
  ]
}
*/
inline std::uint64_t mix64(std::uint64_t x) {
  // 上位ビットへ下位ビットの変化を伝える
  x ^= x >> 33;
  x *= 0xff51afd7ed558ccdULL;
  x ^= x >> 33;
  x *= 0xc4ceb9fe1a85ec53ULL;
  x ^= x >> 33;
  return x;
}

/*
{
  "責務": { "rank_of": "ハッシュの下位ビットから、先頭の 0 の数に基づく順位を求める" },
  "処理": [
    "下位 width ビットだけを取り出す",
    "上の位から連続する 0 の数を数える",
    "数えた 0 の数に 1 を足して順位とする（全部 0 なら width + 1）"
  ],
  "引数": {
    "bits": "ハッシュ値（上位ビットは使わない）",
    "width": "順位の計算に使うビット幅（64 から精度を引いた値）"
  },
  "戻り値": { "rank": "1 以上 width + 1 以下の順位" },
  "副作用": {},
  "エラー": {},
  "補足": ["width は 48 以上 60 以下で呼ばれる前提のため、戻り値は 8 ビットに収まる"]
}
*/
inline std::uint8_t rank_of(std::uint64_t bits, unsigned width) {
  // 下位 width ビットだけを残すマスク
  const std::uint64_t mask = (std::uint64_t{1} << width) - 1ULL;
  // 順位の計算に使う値
  const std::uint64_t low = bits & mask;
  // 先頭から連続する 0 の数
  unsigned zeros = 0;
  // 上の位から順に調べる
  for (unsigned i = width; i-- > 0;) {
    if (((low >> i) & 1ULL) != 0ULL) {
      break;
    }
    ++zeros;
  }
  return static_cast<std::uint8_t>(zeros + 1);
}

/*
{
  "責務": { "validate_precision": "精度が許される範囲（4 以上 16 以下）にあるかを確かめ、符号なしの値で返す" },
  "処理": [
    "精度が 4 未満、または 16 を超えていれば例外を投げる",
    "範囲内なら、符号なしの値に変換して返す"
  ],
  "引数": { "precision": "レジスタ数を 2 の何乗にするかを表す値" },
  "戻り値": { "precision": "検査を通った精度（符号なし）" },
  "副作用": {},
  "エラー": { "std::invalid_argument": "精度が 4 未満、または 16 を超える" },
  "補足": ["負の値も範囲外として同じ例外になる"]
}
*/
inline unsigned validate_precision(int precision) {
  // 範囲外は、符号の扱いを含めてここで止める
  if (precision < 4 || precision > 16) {
    throw std::invalid_argument("precision は 4 以上 16 以下で指定してください");
  }
  return static_cast<unsigned>(precision);
}

/*
{
  "責務": { "alpha_constant": "レジスタ数に応じた補正係数 alpha_m を返す" },
  "処理": [
    "レジスタ数が 16、32、64 の場合は、出典の表の値を返す",
    "それ以外は、0.7213 / (1 + 1.079 / m) で求める"
  ],
  "引数": { "m": "レジスタ数（2 の累乗）" },
  "戻り値": { "alpha": "補正係数 alpha_m" },
  "副作用": {},
  "エラー": {},
  "補足": ["精度 4 から 16 までのレジスタ数で呼ばれる前提"]
}
*/
inline double alpha_constant(double m) {
  // 小さいレジスタ数は、表の定数を使う
  if (m == 16.0) {
    return 0.673;
  }
  if (m == 32.0) {
    return 0.697;
  }
  if (m == 64.0) {
    return 0.709;
  }
  // それ以外は近似式を使う
  return 0.7213 / (1.0 + 1.079 / m);
}

}  // namespace detail

/*
{
  "責務": { "hyperloglog": "文字列の異なり数を、少ないメモリで近似して数える" },
  "フィールド": {
    "precision_": "精度。レジスタ数を 2 の precision_ 乗にする（4 以上 16 以下）",
    "registers_": "各レジスタに記録した、観測した最大の順位。長さは 2 の precision_ 乗"
  },
  "処理": [
    "コンストラクタで精度を検査し、同じ長さのレジスタを 0 で初期化する",
    "add でハッシュを計算し、上位ビットでレジスタを選ぶ",
    "下位ビットの順位で、選んだレジスタの最大値を更新する",
    "estimate で調和平均から推定値を求め、小さい場合は線形計数で補正する",
    "merge で同じ精度のレジスタを要素ごとの最大値で合わせる"
  ],
  "副作用": { "内部のレジスタ": "add と merge で値が更新される" },
  "エラー": {
    "std::invalid_argument": "コンストラクタで精度が範囲外、merge で精度が違うカウンタを渡した場合"
  },
  "補足": [
    "所有権は std::vector だけで管理し、生ポインタは使わない",
    "ハッシュは 64 ビットの FNV-1a を使い、その結果を mix64 で攪拌する",
    "大きい範囲の補正は行わない（64 ビットのハッシュでは不要と判断している）"
  ]
}
*/
class hyperloglog {
public:
  /*
  {
    "責務": { "hyperloglog": "精度を指定して、0 で初期化したカウンタを作る" },
    "処理": [
      "精度を検査する",
      "2 の precision 乗の個数のレジスタを、0 で用意する"
    ],
    "引数": { "precision": "精度（4 以上 16 以下）。レジスタ数は 2 の precision 乗" },
    "戻り値": [],
    "副作用": {},
    "エラー": { "std::invalid_argument": "precision が 4 未満、または 16 を超える" },
    "補足": ["精度が大きいほど誤差は小さくなるが、メモリも増える"]
  }
  */
  explicit hyperloglog(int precision)
      : precision_(detail::validate_precision(precision)),
        registers_(std::size_t{1} << precision_, 0) {}

  /*
  {
    "責務": { "add": "文字列（UTF-8 のバイト列）をカウンタに追加する" },
    "処理": [
      "FNV-1a の 64 ビットハッシュを計算し、mix64 で攪拌する",
      "上位 precision ビットをレジスタの番号にする",
      "残りの下位ビットから順位を求める",
      "レジスタの値より大きければ、その順位で更新する"
    ],
    "引数": { "bytes": "追加する文字列のバイト列。空でもよい" },
    "戻り値": [],
    "副作用": { "内部のレジスタ": "対応するレジスタの値を、必要なら大きくする" },
    "エラー": {},
    "補足": ["同じ文字列を何度追加しても、レジスタの状態は変わらない"]
  }
  */
  void add(std::string_view bytes) {
    // FNV-1a の結果を攪拌した 64 ビットのハッシュ値
    const std::uint64_t h = detail::mix64(detail::fnv1a64(bytes));
    // 残りのビット幅（64 から精度を引いた値）
    const unsigned width = 64U - precision_;
    // 上位 precision ビットをレジスタの番号にする
    const std::size_t index = static_cast<std::size_t>(h >> width);
    // 下位ビットから順位を求める
    const std::uint8_t rank = detail::rank_of(h, width);
    // 観測した最大の順位だけを残す
    if (rank > registers_[index]) {
      registers_[index] = rank;
    }
  }

  /*
  {
    "責務": { "estimate": "これまでに追加された異なり数の推定値を返す" },
    "処理": [
      "各レジスタについて 2 の -値 乗を合計し、0 のレジスタの数を数える",
      "調和平均の式で生の推定値を求める",
      "生の推定値が 2.5 m 以下で、0 のレジスタがあれば線形計数で補正する",
      "それ以外は生の推定値を返す"
    ],
    "戻り値": { "estimate": "異なり数の推定値（0 以上の実数）" },
    "副作用": {},
    "エラー": {},
    "補足": [
      "追加が無ければ 0 を返す",
      "補正の閾値は 2.5 m（m はレジスタ数）"
    ]
  }
  */
  double estimate() const {
    // レジスタ数を実数で持つ
    const double m = static_cast<double>(registers_.size());
    // 2 の -r 乗の合計
    double sum = 0.0;
    // 値が 0 のレジスタの数
    std::size_t zeros = 0;
    for (std::uint8_t r : registers_) {
      sum += std::ldexp(1.0, -static_cast<int>(r));
      if (r == 0) {
        ++zeros;
      }
    }
    // 調和平均による生の推定値
    const double alpha = detail::alpha_constant(m);
    const double raw = alpha * m * m / sum;
    // 小さい範囲では、空のレジスタの数から線形計数で求める
    if (raw <= 2.5 * m && zeros > 0) {
      return m * std::log(m / static_cast<double>(zeros));
    }
    return raw;
  }

  /*
  {
    "責務": { "merge": "同じ精度の別のカウンタを合併し、自分を両方の和集合の状態にする" },
    "処理": [
      "精度が同じかを検査する",
      "レジスタを番号ごとに比べ、大きい方の値を残す"
    ],
    "引数": { "other": "合併する別のカウンタ。精度は自分と同じである必要がある" },
    "戻り値": [],
    "副作用": { "内部のレジスタ": "自分のレジスタの値を、other の値との最大値で更新する" },
    "エラー": { "std::invalid_argument": "精度が違うカウンタを渡した場合" },
    "補足": [
      "全部を 1 つのカウンタに入れた結果と、同じ状態になる",
      "other 自身は変更しない"
    ]
  }
  */
  void merge(const hyperloglog& other) {
    // 精度が違えばレジスタの対応が取れないため、例外にする
    if (other.precision_ != precision_) {
      throw std::invalid_argument("精度が違うカウンタは merge できません");
    }
    // 番号ごとに最大値を残す
    for (std::size_t i = 0; i < registers_.size(); ++i) {
      if (other.registers_[i] > registers_[i]) {
        registers_[i] = other.registers_[i];
      }
    }
  }

private:
  // 精度（レジスタ数を 2 の何乗にするか）
  unsigned precision_;
  // 各レジスタの最大の順位
  std::vector<std::uint8_t> registers_;
};

}  // namespace jp_hyperloglog
