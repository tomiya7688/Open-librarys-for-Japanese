#pragma once

#include <cstdint>
#include <stdexcept>

namespace jp_pcg32 {

/*
{
  "責務": { "pcg32": "PCG-XSH-RR（32 ビット出力）の擬似乱数生成器の状態と操作を持つ" },
  "処理": [
    "コンストラクタで状態と増分を設定し、論文の手順で初期化する",
    "next_u32 で状態を 1 歩進め、直前の状態から 32 ビットの値を作る",
    "bounded で拒否サンプリングにより偏りのない範囲内の値を返す"
  ],
  "フィールド": {
    "state_": "64 ビットの内部状態",
    "inc_": "奇数の増分（(stream << 1) | 1）"
  },
  "副作用": { "内部状態": "next_u32 と bounded の呼び出しで状態が進む" },
  "エラー": { "std::invalid_argument": "bounded(0) を呼んだ時" },
  "補足": [
    "コピーは状態と増分を複製するため、コピー元と同じ列を別々に出す",
    "同じ seed と stream からは同じ列が出る"
  ]
}
*/
class pcg32 {
public:
    /*
    {
      "責務": { "pcg32 コンストラクタ": "seed と stream から生成器を作り、初期化する" },
      "処理": [
        "増分を (stream << 1) | 1 に設定する",
        "状態を 0 にして 1 歩進め、seed を足してから、もう 1 歩進める"
      ],
      "引数": {
        "seed": "初期状態のもとになる値",
        "stream": "列を分けるための番号（増分の上位へ入る）"
      },
      "戻り値": {},
      "副作用": { "内部状態": "状態と増分を設定する" },
      "エラー": {},
      "補足": ["explicit のため、暗黙の変換では作られない"]
    }
    */
    // seed と stream は同じ型だが意味が違う。呼び出し順は公開仕様で固定しているため、警告を抑える
    explicit pcg32(std::uint64_t seed, std::uint64_t stream) noexcept  // NOLINT(bugprone-easily-swappable-parameters)
        : state_(0U), inc_((stream << 1U) | 1U) {
        // 論文の初期化手順: 1 歩進め、seed を足し、もう 1 歩進める
        step();
        state_ += seed;
        step();
    }

    /*
    {
      "責務": { "next_u32": "32 ビットの擬似乱数を 1 つ返し、状態を 1 歩進める" },
      "処理": [
        "現在の状態を退避し、退避した状態から状態を 1 歩進める",
        "退避した状態を右へ 18 ビットずらして排他的論理和を取り、右へ 27 ビットずらして 32 ビットに縮める",
        "退避した状態の上位 5 ビットを回転量にして、32 ビットを右へ回転する"
      ],
      "引数": {},
      "戻り値": { "value": "0 から 2^32 - 1 までの擬似乱数" },
      "副作用": { "内部状態": "状態を 1 歩進める" },
      "エラー": {},
      "補足": ["出力は更新前の状態から作る（論文の PCG-XSH-RR の定義）"]
    }
    */
    std::uint32_t next_u32() noexcept {
        // 更新前の状態を退避し、出力はこの値から作る
        const std::uint64_t old_state = state_;
        step();
        // xorshift で上位ビットを下位へ混ぜ、32 ビットへ縮める
        const auto xorshifted = static_cast<std::uint32_t>(((old_state >> 18U) ^ old_state) >> 27U);
        // 回転量は上位 5 ビット（0 から 31）
        const auto rot = static_cast<std::uint32_t>(old_state >> 59U);
        return rotate_right32(xorshifted, rot);
    }

    /*
    {
      "責務": { "bounded": "0 以上 n 未満の一様な値を、拒否サンプリングで偏りなく返す" },
      "処理": [
        "n が 0 なら std::invalid_argument を投げる",
        "2^32 を n で割った余りを棄却の境界にする",
        "next_u32 の値が境界以上の間は引き直し、残った値を n で割った余りを返す"
      ],
      "引数": {
        "n": "上限（この値は含まない）。1 以上でなければならない"
      },
      "戻り値": { "value": "0 以上 n 未満の一様な擬似乱数" },
      "副作用": { "内部状態": "棄却が起きた場合、next_u32 を複数回呼ぶ" },
      "エラー": { "std::invalid_argument": "n が 0 の時" },
      "補足": ["剰余による偏りを避けるため、棄却サンプリングを用いる"]
    }
    */
    std::uint32_t bounded(std::uint32_t n) {
        if (n == 0U) {
            throw std::invalid_argument("jp_pcg32::pcg32::bounded: n は 1 以上でなければなりません");
        }
        // 2^32 を n で割った余り（棄却する値の個数）を、32 ビット演算で求める
        const std::uint32_t threshold = static_cast<std::uint32_t>(0U - n) % n;
        // 境界未満の値は偏りを生むので引き直す
        for (;;) {
            const std::uint32_t r = next_u32();
            if (r >= threshold) {
                return r % n;
            }
        }
    }

private:
    /*
    {
      "責務": { "step": "線形合同法で内部状態を 1 歩進める" },
      "処理": [
        "状態に乗数を掛け、増分を足して 64 ビットで折り返す"
      ],
      "引数": {},
      "戻り値": {},
      "副作用": { "内部状態": "state_ を更新する" },
      "エラー": {},
      "補足": ["乗数は 64 ビット LCG の定数（論文の記述どおり）"]
    }
    */
    void step() noexcept {
        // 64 ビットの線形合同法（符号なしの折り返し）
        state_ = state_ * kMultiplier + inc_;
    }

    /*
    {
      "責務": { "rotate_right32": "32 ビットの値を右へ回転する" },
      "処理": [
        "回転量が 0 なら値をそのまま返す",
        "右へずらした値と左へずらした値を or で合わせる"
      ],
      "引数": {
        "x": "回転する 32 ビットの値",
        "rot": "回転量（0 から 31）"
      },
      "戻り値": { "value": "右へ rot ビット回転した値" },
      "副作用": {},
      "エラー": {},
      "補足": ["左シフト量を (32 - rot) & 31 にし、rot が 0 でも未定義動作にならないようにする"]
    }
    */
    static std::uint32_t rotate_right32(std::uint32_t x, std::uint32_t rot) noexcept {
        // 左へずらす量を 0 から 31 に収める（rot が 0 のとき 32 ビットずらさないため）
        const std::uint32_t left = (0U - rot) & 31U;
        return (x >> rot) | (x << left);
    }

    // 64 ビット LCG の乗数
    static constexpr std::uint64_t kMultiplier = 6364136223846793005ULL;

    // 64 ビットの内部状態
    std::uint64_t state_;
    // 奇数の増分（stream で決まる）
    std::uint64_t inc_;
};

/*
{
  "責務": { "乱数生成": "seed と stream から pcg32 の生成器を作る（日本語の別名）" },
  "処理": [
    "pcg32 のコンストラクタへ引数をそのまま渡す"
  ],
  "引数": {
    "seed": "初期状態のもとになる値",
    "stream": "列を分けるための番号"
  },
  "戻り値": { "gen": "作った生成器" },
  "副作用": {},
  "エラー": {},
  "補足": ["pcg32(seed, stream) と同じ結果になる"]
}
*/
inline pcg32 乱数生成(std::uint64_t seed, std::uint64_t stream) noexcept {  // NOLINT(bugprone-easily-swappable-parameters)
    return pcg32(seed, stream);
}

/*
{
  "責務": { "次の値": "生成器から次の 32 ビットの乱数を取り出す（日本語の別名）" },
  "処理": [
    "gen の next_u32 を呼び、結果を返す"
  ],
  "引数": {
    "gen": "乱数を取り出す生成器（状態が 1 歩進む）"
  },
  "戻り値": { "value": "0 から 2^32 - 1 までの擬似乱数" },
  "副作用": { "内部状態": "gen の状態を 1 歩進める" },
  "エラー": {},
  "補足": ["gen.next_u32() と同じ結果になる"]
}
*/
inline std::uint32_t 次の値(pcg32& gen) noexcept {
    return gen.next_u32();
}

/*
{
  "責務": { "範囲内の値": "生成器から 0 以上 n 未満の一様な値を取り出す（日本語の別名）" },
  "処理": [
    "gen の bounded を呼び、結果を返す"
  ],
  "引数": {
    "gen": "乱数を取り出す生成器（状態が進む）",
    "n": "上限（この値は含まない）。1 以上でなければならない"
  },
  "戻り値": { "value": "0 以上 n 未満の一様な擬似乱数" },
  "副作用": { "内部状態": "gen の状態が進む" },
  "エラー": { "std::invalid_argument": "n が 0 の時" },
  "補足": ["gen.bounded(n) と同じ結果になる"]
}
*/
inline std::uint32_t 範囲内の値(pcg32& gen, std::uint32_t n) {
    return gen.bounded(n);
}

}  // namespace jp_pcg32
