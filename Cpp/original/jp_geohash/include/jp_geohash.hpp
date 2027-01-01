#pragma once

#include <cstddef>
#include <stdexcept>
#include <string>
#include <string_view>

namespace jp_geohash {

// ジオハッシュの文字表（base32。a, i, l, o を含まない）。添字が 5 ビットの値に対応する
inline constexpr std::string_view kBase32 = "0123456789bcdefghjkmnpqrstuvwxyz";

// 文字数（精度）の最小値
inline constexpr std::size_t kMinLength = 1;
// 文字数（精度）の最大値
inline constexpr std::size_t kMaxLength = 12;

/*
{
  "責務": { "GeohashPoint": "ジオハッシュを復号した結果。セルの中心点と、緯度・経度の誤差の半幅を持つ" },
  "フィールド": {
    "latitude": "セルの中心の緯度（度）",
    "longitude": "セルの中心の経度（度）",
    "latitude_error": "緯度の誤差の半幅（度）。真の緯度は latitude ± latitude_error の範囲にある",
    "longitude_error": "経度の誤差の半幅（度）。真の経度は longitude ± longitude_error の範囲にある"
  },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": [
    "誤差の半幅はセルの幅の半分である",
    "精度が高いほど誤差は小さくなる"
  ]
}
*/
struct GeohashPoint {
    // セルの中心の緯度（度）
    double latitude = 0.0;
    // セルの中心の経度（度）
    double longitude = 0.0;
    // 緯度の誤差の半幅（度）
    double latitude_error = 0.0;
    // 経度の誤差の半幅（度）
    double longitude_error = 0.0;
};

namespace detail {

/*
{
  "責務": { "check_length": "ジオハッシュの文字数（精度）が 1 から 12 の範囲にあるかを検査する" },
  "処理": [
    "kMinLength 未満または kMaxLength を超える値なら std::invalid_argument を投げる"
  ],
  "引数": {
    "length": "検査する文字数（精度）"
  },
  "戻り値": {},
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "文字数が 1 から 12 の範囲外"
  },
  "補足": []
}
*/
inline void check_length(std::size_t length) {
    if (length < kMinLength || length > kMaxLength) {
        throw std::invalid_argument("jp_geohash: 文字数（精度）は 1 から 12 の範囲にしてください");
    }
}

/*
{
  "責務": { "check_range": "緯度・経度が、それぞれの範囲に入っているかを検査する（NaN は範囲外）" },
  "処理": [
    "緯度が -90 から 90 の範囲にあるか確かめ、なければ std::invalid_argument を投げる",
    "経度が -180 から 180 の範囲にあるか確かめ、なければ std::invalid_argument を投げる"
  ],
  "引数": {
    "latitude": "検査する緯度（度）",
    "longitude": "検査する経度（度）"
  },
  "戻り値": {},
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "緯度または経度が範囲外、または NaN"
  },
  "補足": [
    "比較を否定形ではなく肯定形で書き、NaN が範囲内と判定されないようにしている"
  ]
}
*/
inline void check_range(double latitude, double longitude) {
    // NaN は全ての比較が偽になるので、肯定形の条件で弾く
    if (!(latitude >= -90.0 && latitude <= 90.0)) {
        throw std::invalid_argument("jp_geohash: 緯度は -90 から 90 の範囲にしてください");
    }
    if (!(longitude >= -180.0 && longitude <= 180.0)) {
        throw std::invalid_argument("jp_geohash: 経度は -180 から 180 の範囲にしてください");
    }
}

/*
{
  "責務": { "char_to_value": "ジオハッシュの 1 文字を、0 から 31 の 5 ビットの値に変換する" },
  "処理": [
    "文字表 kBase32 から文字の位置を探す",
    "見つからなければ std::invalid_argument を投げる"
  ],
  "引数": {
    "c": "変換する 1 文字"
  },
  "戻り値": {
    "value": "文字に対応する 0 から 31 の値"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "文字表にない文字（大文字や a, i, l, o を含む）"
  },
  "補足": ["大文字は受け付けない（標準の小文字の文字表に限る）"]
}
*/
inline std::size_t char_to_value(char c) {
    const std::size_t pos = kBase32.find(c);
    if (pos == std::string_view::npos) {
        throw std::invalid_argument("jp_geohash: 使えない文字があります");
    }
    return pos;
}

}  // namespace detail

/*
{
  "責務": { "geohash_encode": "緯度・経度を、指定した文字数のジオハッシュ文字列へ符号化する" },
  "処理": [
    "緯度・経度が範囲内か、文字数が 1 から 12 か検査する",
    "緯度 -90〜90、経度 -180〜180 の範囲を、経度から始めて交互に二分する",
    "各区間の中点以上なら 1、未満なら 0 のビットを作る",
    "5 ビットごとに文字表の文字へ変換し、指定した文字数に達するまで続ける"
  ],
  "引数": {
    "latitude": "符号化する緯度（度）。-90 から 90",
    "longitude": "符号化する経度（度）。-180 から 180",
    "precision": "出力する文字数。1 から 12"
  },
  "戻り値": {
    "hash": "ジオハッシュの文字列（小文字の base32）"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "緯度・経度が範囲外、NaN、または文字数が 1 から 12 の範囲外"
  },
  "補足": [
    "ビットは経度から始まり、経度と緯度が交互に現れる",
    "例: (0, 0) の 6 文字は s00000"
  ]
}
*/
inline std::string geohash_encode(double latitude, double longitude, std::size_t precision) {
    detail::check_range(latitude, longitude);
    detail::check_length(precision);

    // 現在の区間（緯度・経度それぞれの下限と上限）
    double lat_lo = -90.0;
    double lat_hi = 90.0;
    double lon_lo = -180.0;
    double lon_hi = 180.0;
    // 次のビットが経度のものなら真（経度から始める）
    bool is_longitude = true;
    // 5 ビットをまだ文字にしていない途中の値
    std::size_t current = 0;
    int bit_count = 0;
    std::string out;
    out.reserve(precision);

    while (out.size() < precision) {
        // 区間を二分し、値が中点以上なら 1 を、未満なら 0 を得る
        std::size_t bit = 0;
        if (is_longitude) {
            const double mid = (lon_lo + lon_hi) / 2.0;
            if (longitude >= mid) {
                bit = 1;
                lon_lo = mid;
            } else {
                lon_hi = mid;
            }
        } else {
            const double mid = (lat_lo + lat_hi) / 2.0;
            if (latitude >= mid) {
                bit = 1;
                lat_lo = mid;
            } else {
                lat_hi = mid;
            }
        }
        current = (current << 1) | bit;
        ++bit_count;
        is_longitude = !is_longitude;

        // 5 ビットそろったら文字表の文字にする
        if (bit_count == 5) {
            out.push_back(kBase32[current]);
            current = 0;
            bit_count = 0;
        }
    }
    return out;
}

/*
{
  "責務": { "geohash_decode": "ジオハッシュ文字列を、セルの中心点と誤差の半幅へ復号する" },
  "処理": [
    "文字数が 1 から 12 か検査する",
    "各文字を 5 ビットの値に変換し、ビットを上位から順に取り出す",
    "経度から始めて交互に、区間をビットに応じた半分へ狭める",
    "最後の区間の中点を中心点とし、区間の幅の半分を誤差の半幅とする"
  ],
  "引数": {
    "hash": "復号するジオハッシュの文字列（小文字の base32）"
  },
  "戻り値": {
    "point": "中心点（緯度・経度）と、緯度・経度の誤差の半幅"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "文字数が 1 から 12 の範囲外、または文字表にない文字を含む"
  },
  "補足": [
    "誤差の半幅は区間の幅の 1/2 で、真の値はこの範囲に必ず入る"
  ]
}
*/
inline GeohashPoint geohash_decode(std::string_view hash) {
    detail::check_length(hash.size());

    // 現在の区間（緯度・経度それぞれの下限と上限）
    double lat_lo = -90.0;
    double lat_hi = 90.0;
    double lon_lo = -180.0;
    double lon_hi = 180.0;
    // 次のビットが経度のものなら真（経度から始める）
    bool is_longitude = true;

    for (char c : hash) {
        const std::size_t value = detail::char_to_value(c);
        // 文字の 5 ビットを上位から順に使う
        for (int shift = 4; shift >= 0; --shift) {
            const bool bit = ((value >> shift) & 1u) != 0;
            if (is_longitude) {
                const double mid = (lon_lo + lon_hi) / 2.0;
                if (bit) {
                    lon_lo = mid;
                } else {
                    lon_hi = mid;
                }
            } else {
                const double mid = (lat_lo + lat_hi) / 2.0;
                if (bit) {
                    lat_lo = mid;
                } else {
                    lat_hi = mid;
                }
            }
            is_longitude = !is_longitude;
        }
    }

    GeohashPoint point;
    point.latitude = (lat_lo + lat_hi) / 2.0;
    point.longitude = (lon_lo + lon_hi) / 2.0;
    point.latitude_error = (lat_hi - lat_lo) / 2.0;
    point.longitude_error = (lon_hi - lon_lo) / 2.0;
    return point;
}

/*
{
  "責務": { "ジオハッシュ_符号化": "geohash_encode の日本語の別名" },
  "処理": ["geohash_encode にそのまま委譲する"],
  "引数": {
    "latitude": "符号化する緯度（度）",
    "longitude": "符号化する経度（度）",
    "precision": "出力する文字数（1 から 12）"
  },
  "戻り値": {
    "hash": "ジオハッシュの文字列"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "緯度・経度が範囲外、または文字数が範囲外"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline std::string ジオハッシュ_符号化(double latitude, double longitude, std::size_t precision) {
    return geohash_encode(latitude, longitude, precision);
}

/*
{
  "責務": { "ジオハッシュ_復号": "geohash_decode の日本語の別名" },
  "処理": ["geohash_decode にそのまま委譲する"],
  "引数": {
    "hash": "復号するジオハッシュの文字列"
  },
  "戻り値": {
    "point": "中心点と誤差の半幅"
  },
  "副作用": {},
  "エラー": {
    "std::invalid_argument": "文字数が範囲外、または文字表にない文字を含む"
  },
  "補足": ["UTF-8 の識別子で提供する同名の inline 関数"]
}
*/
inline GeohashPoint ジオハッシュ_復号(std::string_view hash) {
    return geohash_decode(hash);
}

}  // namespace jp_geohash
