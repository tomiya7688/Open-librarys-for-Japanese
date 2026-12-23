#ifndef OLJ_JP_CUCKOO_FILTER_HPP
#define OLJ_JP_CUCKOO_FILTER_HPP

#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace jp_cuckoo_filter {

namespace detail {

/*
{
  "責務": { "mix64": "64ビットの値を撹拌して上位と下位の差を散らす自前の混合関数" },
  "処理": ["上位ビットを下位へ移す", "定数を掛けて値を散らす", "同じ操作をもう一度行う"],
  "引数": { "x": "撹拌する64ビット値" },
  "戻り値": { "result": "撹拌後の64ビット値" },
  "補足": ["同じ入力には必ず同じ出力を返す", "暗号用途には使わない"]
}
*/
inline std::uint64_t mix64(std::uint64_t x) noexcept {
    // 上位ビットを下位へ移して差を広げる
    x ^= x >> 31;
    x *= 0x9E3779B97F4A7C15ULL;
    x ^= x >> 29;
    x *= 0xD6E8FEB86659FD93ULL;
    x ^= x >> 32;
    return x;
}

/*
{
  "責務": { "hash_key": "キー文字列から seed で決まる64ビットのハッシュ値を作る" },
  "処理": ["FNV-1a の初期値を seed で変える", "1バイトずつ xor と乗算で取り込む", "最後に mix64 で撹拌する"],
  "引数": {
    "key": "ハッシュするキー文字列",
    "seed": "ハッシュの系列を決める値"
  },
  "戻り値": { "result": "64ビットのハッシュ値" },
  "補足": ["同じ key と seed からは同じ値になる", "文字は符号なし char として扱う"]
}
*/
inline std::uint64_t hash_key(std::string_view key, std::uint64_t seed) noexcept {
    // 初期値を seed で変え、seed ごとに別のハッシュ系列にする
    std::uint64_t h = 0xCBF29CE484222325ULL ^ mix64(seed);
    for (const char c : key) {
        // 符号付き char の拡張を避けるため、符号なしに直してから取り込む
        h ^= static_cast<std::uint64_t>(static_cast<unsigned char>(c));
        h *= 0x100000001B3ULL;
    }
    return mix64(h);
}

}  // namespace detail

/*
{
  "責務": { "cuckoo_filter": "削除できる近似所属判定（偽陽性はあり、偽陰性はない）を提供する" },
  "フィールド": {
    "fingerprint_bits_": "指紋の長さ（ビット数、1〜16）",
    "fingerprint_mask_": "指紋を取り出すためのビットマスク",
    "seed_": "ハッシュの系列を決める値",
    "rng_state_": "押し出し先を選ぶための乱数の内部状態（0 にはならない）",
    "bucket_mask_": "バケット数から作るインデックス用のマスク（バケット数 - 1）",
    "size_": "現在格納している指紋の数",
    "slots_": "全バケットの枠を一列に並べたもの（0 は空き、それ以外は指紋）"
  },
  "処理": [
    "コンストラクタで指紋の長さを検査し、バケット数を 2 の冪に丸めて枠を確保する",
    "insert で空きのある2つのバケットに指紋を入れ、無ければ押し出しを行う",
    "contains で2つのバケットを調べる",
    "erase で指紋を1つ取り除く"
  ]
}
*/
class cuckoo_filter {
public:
    /*
    {
      "責務": { "cuckoo_filter": "容量と指紋の長さを指定してフィルタを作る" },
      "処理": ["指紋の長さを検査する", "容量から2の冪のバケット数を決める", "枠を空き状態で確保する"],
      "引数": {
        "capacity": "格納したい要素数の目安（1 以上）",
        "fingerprint_bits": "指紋の長さ（1〜16、既定 8）",
        "seed": "ハッシュの系列を決める値（既定 0）"
      },
      "戻り値": [],
      "副作用": { "内部の枠": "バケット数 × 4 の枠を確保する" },
      "エラー": {
        "std::invalid_argument": "capacity が 0 または上限を超える、または fingerprint_bits が 1〜16 の範囲外"
      },
      "補足": [
        "実際の枠数は、容量を 4 で割った値以上の 2 の冪に丸めた値 × 4 になる",
        "上限は 2^40 要素とする"
      ]
    }
    */
    cuckoo_filter(std::size_t capacity, unsigned fingerprint_bits = 8, std::uint64_t seed = 0);

    /*
    {
      "責務": { "insert": "キーを追加する" },
      "処理": [
        "キーからバケット位置と指紋を求める",
        "2つのバケットのどちらかに空きがあれば入れる",
        "無ければ指紋を押し出しながら別のバケットへ移す",
        "最大回数に達したら、押し出しの変更を元に戻す"
      ],
      "引数": { "key": "追加するキー文字列" },
      "戻り値": { "result": "追加できたら true、満杯で追加できなかったら false" },
      "副作用": { "内部の枠": "成功時は指紋を格納する。失敗時は変更しない" },
      "補足": [
        "同じキーを2回入れると、2つの指紋が格納される",
        "失敗しても既存の要素は失わない"
      ]
    }
    */
    bool insert(std::string_view key);

    /*
    {
      "責務": { "contains": "キーが含まれるかを判定する（偽陽性はあり、偽陰性はない）" },
      "処理": ["キーからバケット位置と指紋を求める", "2つのバケットに同じ指紋があるか調べる"],
      "引数": { "key": "判定するキー文字列" },
      "戻り値": { "result": "含まれる可能性があれば true、含まれないことが確かなら false" },
      "補足": ["追加していないキーでも、指紋が一致すると true になることがある"]
    }
    */
    bool contains(std::string_view key) const;

    /*
    {
      "責務": { "erase": "キーに対応する指紋を1つ削除する" },
      "処理": ["キーからバケット位置と指紋を求める", "2つのバケットから同じ指紋を1つ探して消す"],
      "引数": { "key": "削除するキー文字列" },
      "戻り値": { "result": "削除できたら true、見つからなければ false" },
      "副作用": { "内部の枠": "見つかった指紋を空きにする" },
      "補足": [
        "追加していないキーを削除すると、別のキーの指紋を消すことがある",
        "同じキーを2回入れた場合は、1回の erase で1つだけ消える"
      ]
    }
    */
    bool erase(std::string_view key);

    /*
    {
      "責務": { "size": "現在格納している指紋の数を返す" },
      "処理": ["内部のカウンタをそのまま返す"],
      "引数": {},
      "戻り値": { "result": "格納している指紋の数" },
      "補足": ["同じキーを複数回入れると、その回数分だけ数える"]
    }
    */
    std::size_t size() const noexcept;

    /*
    {
      "責務": { "slot_count": "確保した枠の総数を返す" },
      "処理": ["バケット数に 1 バケットの枠数を掛けて返す"],
      "引数": {},
      "戻り値": { "result": "枠の総数（容量を 4 で割った値以上の 2 の冪 × 4）" },
      "補足": ["size() がこの値を超えることはない"]
    }
    */
    std::size_t slot_count() const noexcept;

    /*
    {
      "責務": { "fingerprint_bits": "指紋の長さ（ビット数）を返す" },
      "処理": ["コンストラクタで決めた値を返す"],
      "引数": {},
      "戻り値": { "result": "指紋の長さ（1〜16）" },
      "補足": []
    }
    */
    unsigned fingerprint_bits() const noexcept;

private:
    /*
    {
      "責務": { "location": "キーから求めた2つのバケット位置と指紋をまとめる" },
      "フィールド": {
        "index1": "1つ目のバケット位置",
        "index2": "2つ目のバケット位置（index1 と対になる位置）",
        "fingerprint": "格納する指紋（0 にはならない）"
      },
      "処理": ["locate の結果を受け取って比較や格納に使う"]
    }
    */
    struct location {
        std::size_t index1;
        std::size_t index2;
        std::uint16_t fingerprint;
    };

    /*
    {
      "責務": { "undo_step": "押し出しで書き換えた枠の位置と元の値を記録する" },
      "フィールド": {
        "position": "書き換えた枠の位置",
        "previous": "書き換える前の指紋"
      },
      "処理": ["insert の押し出し中に1手ずつ記録する", "失敗時に逆順で戻す"]
    }
    */
    struct undo_step {
        std::size_t position;
        std::uint16_t previous;
    };

    /*
    {
      "責務": { "validated_bits": "指紋の長さが 1〜16 か検査して、そのまま返す" },
      "処理": ["範囲外なら例外を投げる", "範囲内ならそのまま返す"],
      "引数": { "bits": "検査する指紋の長さ" },
      "戻り値": { "result": "検査を通った指紋の長さ" },
      "エラー": { "std::invalid_argument": "bits が 1 未満または 16 を超える" }
    }
    */
    static unsigned validated_bits(unsigned bits);

    /*
    {
      "責務": { "bucket_count_for": "容量から、2 の冪のバケット数を決める" },
      "処理": [
        "容量が 0 または上限を超えていないか検査する",
        "容量を 4 で割って切り上げ、必要なバケット数を求める",
        "1 から倍々にして必要数以上になる最小の 2 の冪を返す"
      ],
      "引数": { "capacity": "格納したい要素数の目安" },
      "戻り値": { "result": "2 の冪のバケット数" },
      "エラー": { "std::invalid_argument": "capacity が 0 または上限（2^40）を超える" }
    }
    */
    static std::size_t bucket_count_for(std::size_t capacity);

    /*
    {
      "責務": { "locate": "キーからバケット位置と指紋を求める" },
      "処理": ["キーのハッシュ値を求める", "下位ビットから1つ目のバケット位置を決める", "別のハッシュから指紋を決める", "指紋からもう1つのバケット位置を求める"],
      "引数": { "key": "位置を求めるキー文字列" },
      "戻り値": { "result": "2つのバケット位置と指紋" },
      "補足": ["同じキーからは同じ結果になる"]
    }
    */
    location locate(std::string_view key) const noexcept;

    /*
    {
      "責務": { "fingerprint_of": "ハッシュ値から指紋を作る" },
      "処理": ["ハッシュ値を撹拌する", "指紋の長さに合わせてマスクする", "0 になった時は 1 にする（0 は空きを表すため）"],
      "引数": { "h": "キーのハッシュ値" },
      "戻り値": { "result": "1 以上、指紋の長さ以内の値" },
      "補足": ["指紋の長さが 1 ビットの時は、常に 1 になる"]
    }
    */
    std::uint16_t fingerprint_of(std::uint64_t h) const noexcept;

    /*
    {
      "責務": { "alt_index": "指紋を使って、もう一方のバケット位置を求める" },
      "処理": ["指紋を撹拌してバケット数で切り詰める", "現在の位置と xor する"],
      "引数": {
        "index": "指紋が今入っているバケット位置",
        "fingerprint": "そのバケットに入っている指紋"
      },
      "戻り値": { "result": "もう一方のバケット位置" },
      "補足": ["2回適用すると元の位置に戻る（対称性）"]
    }
    */
    std::size_t alt_index(std::size_t index, std::uint16_t fingerprint) const noexcept;

    /*
    {
      "責務": { "next_random": "押し出し先を選ぶための乱数を1つ進めて返す" },
      "処理": ["xorshift で内部状態を進める", "進めた状態を返す"],
      "戻り値": { "result": "64ビットの乱数" },
      "副作用": { "rng_state_": "内部状態を更新する" }
    }
    */
    std::uint64_t next_random() noexcept;

    /*
    {
      "責務": { "bucket_has": "バケットに指定の指紋があるかを調べる" },
      "処理": ["バケットの枠を先頭から順に見る", "一致する枠があれば true を返す"],
      "引数": {
        "index": "調べるバケット位置",
        "fingerprint": "探す指紋"
      },
      "戻り値": { "result": "一致する枠があれば true" }
    }
    */
    bool bucket_has(std::size_t index, std::uint16_t fingerprint) const noexcept;

    /*
    {
      "責務": { "place_if_empty": "バケットに空きがあれば指紋を入れる" },
      "処理": ["バケットの枠を先頭から順に見る", "最初の空きに指紋を書く", "空きが無ければ何もしない"],
      "引数": {
        "index": "入れるバケット位置",
        "fingerprint": "入れる指紋"
      },
      "戻り値": { "result": "入れられたら true、空きが無ければ false" },
      "副作用": { "slots_": "空きの枠に指紋を書く" }
    }
    */
    bool place_if_empty(std::size_t index, std::uint16_t fingerprint) noexcept;

    /*
    {
      "責務": { "remove_one": "バケットから指定の指紋を1つ取り除く" },
      "処理": ["バケットの枠を先頭から順に見る", "最初に一致した枠を空きにする"],
      "引数": {
        "index": "探すバケット位置",
        "fingerprint": "消す指紋"
      },
      "戻り値": { "result": "消せたら true、一致が無ければ false" },
      "副作用": { "slots_": "一致した枠を空きにする" }
    }
    */
    bool remove_one(std::size_t index, std::uint16_t fingerprint) noexcept;

    static constexpr std::size_t kSlotsPerBucket = 4;
    static constexpr std::size_t kMaxKicks = 500;
    static constexpr std::uint64_t kMaxCapacity = std::uint64_t{1} << 40;

    unsigned fingerprint_bits_;
    std::uint16_t fingerprint_mask_;
    std::uint64_t seed_;
    std::uint64_t rng_state_;
    std::size_t bucket_mask_;
    std::size_t size_;
    std::vector<std::uint16_t> slots_;
};

/*
{
  "責務": { "cuckoo_filter::cuckoo_filter": "容量と指紋の長さを検査し、フィルタの初期状態を作る" },
  "処理": ["指紋の長さを検査する", "バケット数を決める", "乱数の初期状態を seed から作る", "枠を0で埋める"]
}
*/
inline cuckoo_filter::cuckoo_filter(std::size_t capacity, unsigned fingerprint_bits, std::uint64_t seed)  // NOLINT(bugprone-easily-swappable-parameters)
    : fingerprint_bits_(validated_bits(fingerprint_bits)),
      fingerprint_mask_(static_cast<std::uint16_t>((1U << fingerprint_bits_) - 1U)),
      seed_(seed),
      rng_state_(detail::mix64(seed ^ 0x5851F42D4C957F2DULL)),
      bucket_mask_(bucket_count_for(capacity) - 1),
      size_(0),
      slots_((bucket_mask_ + 1) * kSlotsPerBucket, 0) {
    // xorshift は内部状態が 0 だと止まるため、0 を避ける
    if (rng_state_ == 0) {
        rng_state_ = 1;
    }
}

/*
{
  "責務": { "cuckoo_filter::insert": "キーを追加する" },
  "処理": [
    "キーからバケット位置と指紋を求める",
    "2つのバケットのどちらかに空きがあれば入れて終わる",
    "空きが無ければ、乱数で選んだ枠の指紋を押し出し、押し出された指紋を別のバケットへ入れる",
    "押し出しを最大回数まで繰り返し、入らなければ記録した変更を逆順に戻す"
  ],
  "引数": { "key": "追加するキー文字列" },
  "戻り値": { "result": "追加できたら true、満杯なら false" },
  "副作用": { "slots_": "成功時のみ枠を書き換える。失敗時は元の状態に戻す" },
  "補足": ["失敗時も既存の要素は失われない", "size() は成功時だけ 1 増える"]
}
*/
inline bool cuckoo_filter::insert(std::string_view key) {
    const location loc = locate(key);
    // まず2つのバケットのどちらかに空きがあれば、そこへ入れる
    if (place_if_empty(loc.index1, loc.fingerprint) || place_if_empty(loc.index2, loc.fingerprint)) {
        ++size_;
        return true;
    }

    // 両方満杯なので、乱数で選んだ方のバケットから押し出しを始める
    std::size_t index = (next_random() & 1U) != 0U ? loc.index2 : loc.index1;
    std::uint16_t moving = loc.fingerprint;
    std::vector<undo_step> log;
    log.reserve(kMaxKicks);

    for (std::size_t kick = 0; kick < kMaxKicks; ++kick) {
        // 押し出す枠を乱数で選び、今の指紋と入れ替える
        const std::size_t position = index * kSlotsPerBucket + static_cast<std::size_t>(next_random() % kSlotsPerBucket);
        const std::uint16_t victim = slots_[position];
        log.push_back(undo_step{position, victim});
        slots_[position] = moving;

        // 押し出された指紋は、今のバケットとは別の位置へ入れる
        moving = victim;
        index = alt_index(index, moving);
        if (place_if_empty(index, moving)) {
            ++size_;
            return true;
        }
    }

    // 最大回数に達したので、記録した書き換えを逆順に戻して元の状態にする
    for (auto it = log.rbegin(); it != log.rend(); ++it) {
        slots_[it->position] = it->previous;
    }
    return false;
}

/*
{
  "責務": { "cuckoo_filter::contains": "キーが含まれるかを判定する" },
  "処理": ["キーからバケット位置と指紋を求める", "2つのバケットに同じ指紋があるか調べる"],
  "引数": { "key": "判定するキー文字列" },
  "戻り値": { "result": "含まれる可能性があれば true、含まれないことが確かなら false" },
  "補足": ["偽陽性はあるが、偽陰性はない"]
}
*/
inline bool cuckoo_filter::contains(std::string_view key) const {
    const location loc = locate(key);
    return bucket_has(loc.index1, loc.fingerprint) || bucket_has(loc.index2, loc.fingerprint);
}

/*
{
  "責務": { "cuckoo_filter::erase": "キーに対応する指紋を1つ削除する" },
  "処理": ["キーからバケット位置と指紋を求める", "2つのバケットから同じ指紋を1つ探して消す", "消せた時だけ件数を 1 減らす"],
  "引数": { "key": "削除するキー文字列" },
  "戻り値": { "result": "削除できたら true、見つからなければ false" },
  "副作用": { "slots_": "見つかった指紋を空きにする", "size_": "削除できた時に 1 減らす" },
  "補足": ["追加していないキーを消すと、別のキーの指紋を消すことがある"]
}
*/
inline bool cuckoo_filter::erase(std::string_view key) {
    const location loc = locate(key);
    if (remove_one(loc.index1, loc.fingerprint) || remove_one(loc.index2, loc.fingerprint)) {
        --size_;
        return true;
    }
    return false;
}

/*
{
  "責務": { "cuckoo_filter::size": "現在格納している指紋の数を返す" },
  "処理": ["内部のカウンタを返す"],
  "引数": {},
  "戻り値": { "result": "格納している指紋の数" }
}
*/
inline std::size_t cuckoo_filter::size() const noexcept {
    return size_;
}

/*
{
  "責務": { "cuckoo_filter::slot_count": "確保した枠の総数を返す" },
  "処理": ["枠の配列の長さを返す"],
  "引数": {},
  "戻り値": { "result": "枠の総数" }
}
*/
inline std::size_t cuckoo_filter::slot_count() const noexcept {
    return slots_.size();
}

/*
{
  "責務": { "cuckoo_filter::fingerprint_bits": "指紋の長さ（ビット数）を返す" },
  "処理": ["コンストラクタで決めた値を返す"],
  "引数": {},
  "戻り値": { "result": "指紋の長さ（1〜16）" }
}
*/
inline unsigned cuckoo_filter::fingerprint_bits() const noexcept {
    return fingerprint_bits_;
}

/*
{
  "責務": { "cuckoo_filter::validated_bits": "指紋の長さが 1〜16 か検査する" },
  "処理": ["範囲外なら invalid_argument を投げる", "範囲内なら値をそのまま返す"],
  "引数": { "bits": "検査する指紋の長さ" },
  "戻り値": { "result": "検査を通った指紋の長さ" },
  "エラー": { "std::invalid_argument": "bits が 1 未満または 16 を超える" }
}
*/
inline unsigned cuckoo_filter::validated_bits(unsigned bits) {
    if (bits < 1U || bits > 16U) {
        throw std::invalid_argument("fingerprint_bits は 1 から 16 の範囲で指定してください");
    }
    return bits;
}

/*
{
  "責務": { "cuckoo_filter::bucket_count_for": "容量から 2 の冪のバケット数を決める" },
  "処理": [
    "容量が 0 または上限を超えていないか検査する",
    "容量を 4 で割って切り上げ、必要なバケット数を求める",
    "1 から倍々にして必要数以上になる最小の 2 の冪を返す"
  ],
  "引数": { "capacity": "格納したい要素数の目安" },
  "戻り値": { "result": "2 の冪のバケット数" },
  "エラー": { "std::invalid_argument": "capacity が 0 または上限（2^40）を超える" }
}
*/
inline std::size_t cuckoo_filter::bucket_count_for(std::size_t capacity) {
    if (capacity == 0) {
        throw std::invalid_argument("capacity は 1 以上で指定してください");
    }
    if (static_cast<std::uint64_t>(capacity) > kMaxCapacity) {
        throw std::invalid_argument("capacity が上限（2^40）を超えています");
    }
    // 必要なバケット数（1 バケットに 4 枠）を切り上げで求める
    const std::size_t need = (capacity + kSlotsPerBucket - 1) / kSlotsPerBucket;
    std::size_t buckets = 1;
    while (buckets < need) {
        buckets <<= 1U;
    }
    return buckets;
}

/*
{
  "責務": { "cuckoo_filter::locate": "キーからバケット位置と指紋を求める" },
  "処理": ["キーのハッシュ値を求める", "下位ビットから1つ目のバケット位置を決める", "指紋を求める", "指紋から2つ目のバケット位置を求める"],
  "引数": { "key": "位置を求めるキー文字列" },
  "戻り値": { "result": "2つのバケット位置と指紋" },
  "補足": ["同じキーからは同じ結果になる"]
}
*/
inline cuckoo_filter::location cuckoo_filter::locate(std::string_view key) const noexcept {
    const std::uint64_t h = detail::hash_key(key, seed_);
    const std::size_t index1 = static_cast<std::size_t>(h) & bucket_mask_;
    const std::uint16_t fp = fingerprint_of(h);
    return location{index1, alt_index(index1, fp), fp};
}

/*
{
  "責務": { "cuckoo_filter::fingerprint_of": "ハッシュ値から指紋を作る" },
  "処理": ["ハッシュ値を別の定数で撹拌する", "指紋の長さに合わせてマスクする", "0 になった時は 1 にする"],
  "引数": { "h": "キーのハッシュ値" },
  "戻り値": { "result": "1 以上、指紋の長さ以内の値" },
  "補足": ["0 は空きを表すため、指紋には使わない", "1 ビットの時は常に 1 になる"]
}
*/
inline std::uint16_t cuckoo_filter::fingerprint_of(std::uint64_t h) const noexcept {
    const auto masked = static_cast<std::uint16_t>(detail::mix64(h ^ 0xA0761D6478BD642FULL) & fingerprint_mask_);
    return masked == 0 ? static_cast<std::uint16_t>(1) : masked;
}

/*
{
  "責務": { "cuckoo_filter::alt_index": "指紋を使って、もう一方のバケット位置を求める" },
  "処理": ["指紋を撹拌してバケット数で切り詰める", "現在の位置と xor する"],
  "引数": {
    "index": "指紋が今入っているバケット位置",
    "fingerprint": "そのバケットに入っている指紋"
  },
  "戻り値": { "result": "もう一方のバケット位置" },
  "補足": ["2回適用すると元の位置に戻る"]
}
*/
inline std::size_t cuckoo_filter::alt_index(std::size_t index, std::uint16_t fingerprint) const noexcept {  // NOLINT(bugprone-easily-swappable-parameters)
    const std::size_t offset = static_cast<std::size_t>(detail::mix64(fingerprint)) & bucket_mask_;
    return index ^ offset;
}

/*
{
  "責務": { "cuckoo_filter::next_random": "押し出し先を選ぶための乱数を1つ進めて返す" },
  "処理": ["xorshift64 で内部状態を進める", "進めた状態を返す"],
  "戻り値": { "result": "64ビットの乱数" },
  "副作用": { "rng_state_": "内部状態を更新する" }
}
*/
inline std::uint64_t cuckoo_filter::next_random() noexcept {
    std::uint64_t x = rng_state_;
    x ^= x << 13U;
    x ^= x >> 7U;
    x ^= x << 17U;
    rng_state_ = x;
    return x;
}

/*
{
  "責務": { "cuckoo_filter::bucket_has": "バケットに指定の指紋があるかを調べる" },
  "処理": ["バケットの枠を先頭から順に見る", "一致する枠があれば true を返す"],
  "引数": {
    "index": "調べるバケット位置",
    "fingerprint": "探す指紋"
  },
  "戻り値": { "result": "一致する枠があれば true" }
}
*/
inline bool cuckoo_filter::bucket_has(std::size_t index, std::uint16_t fingerprint) const noexcept {  // NOLINT(bugprone-easily-swappable-parameters)
    const std::size_t base = index * kSlotsPerBucket;
    for (std::size_t j = 0; j < kSlotsPerBucket; ++j) {
        if (slots_[base + j] == fingerprint) {
            return true;
        }
    }
    return false;
}

/*
{
  "責務": { "cuckoo_filter::place_if_empty": "バケットに空きがあれば指紋を入れる" },
  "処理": ["バケットの枠を先頭から順に見る", "最初の空きに指紋を書く", "空きが無ければ false を返す"],
  "引数": {
    "index": "入れるバケット位置",
    "fingerprint": "入れる指紋"
  },
  "戻り値": { "result": "入れられたら true、空きが無ければ false" },
  "副作用": { "slots_": "空きの枠に指紋を書く" }
}
*/
inline bool cuckoo_filter::place_if_empty(std::size_t index, std::uint16_t fingerprint) noexcept {  // NOLINT(bugprone-easily-swappable-parameters)
    const std::size_t base = index * kSlotsPerBucket;
    for (std::size_t j = 0; j < kSlotsPerBucket; ++j) {
        // 0 を空きとみなす
        if (slots_[base + j] == 0) {
            slots_[base + j] = fingerprint;
            return true;
        }
    }
    return false;
}

/*
{
  "責務": { "cuckoo_filter::remove_one": "バケットから指定の指紋を1つ取り除く" },
  "処理": ["バケットの枠を先頭から順に見る", "最初に一致した枠を空きにする"],
  "引数": {
    "index": "探すバケット位置",
    "fingerprint": "消す指紋"
  },
  "戻り値": { "result": "消せたら true、一致が無ければ false" },
  "副作用": { "slots_": "一致した枠を空きにする" }
}
*/
inline bool cuckoo_filter::remove_one(std::size_t index, std::uint16_t fingerprint) noexcept {  // NOLINT(bugprone-easily-swappable-parameters)
    const std::size_t base = index * kSlotsPerBucket;
    for (std::size_t j = 0; j < kSlotsPerBucket; ++j) {
        if (slots_[base + j] == fingerprint) {
            slots_[base + j] = 0;
            return true;
        }
    }
    return false;
}

}  // namespace jp_cuckoo_filter

#endif  // OLJ_JP_CUCKOO_FILTER_HPP
