#include <cmath>
#include <cstddef>
#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>

#include "jp_geohash.hpp"

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "check_impl": "条件が真であることを検査し、結果を数える" },
  "処理": [
    "検査数を 1 増やす",
    "条件が偽なら失敗数を増やし、検査名と行番号を標準エラーに表示する"
  ],
  "引数": {
    "ok": "検査する条件",
    "expr": "検査した式の文字列",
    "line": "検査を書いた行番号"
  },
  "戻り値": {},
  "副作用": {
    "標準エラー": "失敗時に式と行番号を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  },
  "エラー": {},
  "補足": ["CHECK マクロから呼ぶ"]
}
*/
void check_impl(bool ok, const char* expr, int line) {
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::fprintf(stderr, "FAIL (line %d): %s\n", line, expr);
    }
}

// 条件を検査する。失敗時は式と行番号を表示する
#define CHECK(cond) check_impl((cond), #cond, __LINE__)

/*
{
  "責務": { "throws_invalid_argument": "関数を実行して std::invalid_argument が投げられるかを判定する" },
  "処理": [
    "関数を呼ぶ",
    "std::invalid_argument を捕まえたら真を返す",
    "例外が投げられなければ偽を返す"
  ],
  "引数": {
    "fn": "実行する関数オブジェクト"
  },
  "戻り値": {
    "threw": "std::invalid_argument が投げられたら真"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["他の例外は捕まえず、そのまま伝える"]
}
*/
template <typename Fn>
bool throws_invalid_argument(Fn fn) {
    try {
        fn();
    } catch (const std::invalid_argument&) {
        return true;
    }
    return false;
}

/*
{
  "責務": { "within": "値が中心から誤差の半幅以内にあるかを判定する" },
  "処理": ["|value - center| が error + 1e-12 以下かを返す"],
  "引数": {
    "value": "調べる値",
    "center": "中心の値",
    "error": "誤差の半幅"
  },
  "戻り値": {
    "ok": "範囲内なら真"
  },
  "副作用": {},
  "エラー": {},
  "補足": ["浮動小数の丸め誤差を吸収するため、わずかな余裕を加える"]
}
*/
bool within(double value, double center, double error) {
    return std::fabs(value - center) <= error + 1e-12;
}

/*
{
  "責務": { "LatLon": "テストで使う緯度・経度の組" },
  "フィールド": {
    "latitude": "緯度（度）",
    "longitude": "経度（度）"
  },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": {},
  "エラー": {},
  "補足": []
}
*/
struct LatLon {
    double latitude;
    double longitude;
};

/*
{
  "責務": { "make_random_point": "範囲内のランダムな緯度・経度を作る" },
  "処理": [
    "緯度を -90 から 90、経度を -180 から 180 の一様乱数で決める"
  ],
  "引数": {
    "rng": "乱数生成器（呼び出し側が種を決める）"
  },
  "戻り値": {
    "point": "作った緯度・経度"
  },
  "副作用": { "乱数生成器": "状態を進める" },
  "エラー": {},
  "補足": []
}
*/
LatLon make_random_point(std::mt19937& rng) {
    std::uniform_real_distribution<double> lat_dist(-90.0, 90.0);
    std::uniform_real_distribution<double> lon_dist(-180.0, 180.0);
    LatLon point{};
    point.latitude = lat_dist(rng);
    point.longitude = lon_dist(rng);
    return point;
}

// 公開された既知の例（ezs42 = 北緯 42.6 度、西経 5.6 度付近）を、仕様どおりに照合する
void test_known_examples() {
    CHECK(jp_geohash::geohash_encode(42.6, -5.6, 5) == "ezs42");
    // (0, 0) の 6 文字は s00000（全ビットが中点の扱いで決まる）
    CHECK(jp_geohash::geohash_encode(0.0, 0.0, 6) == "s00000");
    // 公開例 u4pruydqqvj（北緯 57.64911 度、東経 10.40744 度）の 11 文字
    CHECK(jp_geohash::geohash_encode(57.64911, 10.40744, 11) == "u4pruydqqvj");

    // 既知の文字列を復号すると、元の点が誤差の範囲内に入る
    const jp_geohash::GeohashPoint p = jp_geohash::geohash_decode("ezs42");
    CHECK(within(42.6, p.latitude, p.latitude_error));
    CHECK(within(-5.6, p.longitude, p.longitude_error));
}

// 乱数の点で、符号化と復号の往復を確かめる（精度 1 から 12 の全てで）
void test_random_roundtrip() {
    std::mt19937 rng(20261224u);
    std::uniform_int_distribution<std::size_t> precision_dist(jp_geohash::kMinLength, jp_geohash::kMaxLength);
    for (int iter = 0; iter < 2000; ++iter) {
        const LatLon p = make_random_point(rng);
        const std::size_t precision = precision_dist(rng);
        const std::string hash = jp_geohash::geohash_encode(p.latitude, p.longitude, precision);
        CHECK(hash.size() == precision);

        const jp_geohash::GeohashPoint back = jp_geohash::geohash_decode(hash);
        // 元の点は復号したセルの誤差の範囲内にある
        CHECK(within(p.latitude, back.latitude, back.latitude_error));
        CHECK(within(p.longitude, back.longitude, back.longitude_error));
        // セルの中心点を符号化すると、同じ文字列に戻る
        CHECK(jp_geohash::geohash_encode(back.latitude, back.longitude, precision) == hash);
    }
}

// 精度が上がるほど誤差の半幅は小さくなる（緯度・経度とも単調に減る）
void test_error_shrinks_with_precision() {
    const jp_geohash::GeohashPoint p1 = jp_geohash::geohash_decode("u");
    const jp_geohash::GeohashPoint p6 = jp_geohash::geohash_decode("u4pruy");
    const jp_geohash::GeohashPoint p12 = jp_geohash::geohash_decode("u4pruydqqvj4");
    CHECK(p6.latitude_error < p1.latitude_error);
    CHECK(p12.latitude_error < p6.latitude_error);
    CHECK(p6.longitude_error < p1.longitude_error);
    CHECK(p12.longitude_error < p6.longitude_error);
    // 1 文字目は経度 3 ビット（幅 45 度）、緯度 2 ビット（幅 45 度）なので、誤差の半幅は両方 22.5 度
    CHECK(std::fabs(p1.latitude_error - 22.5) < 1e-12);
    CHECK(std::fabs(p1.longitude_error - 22.5) < 1e-12);
}

// 境界の値（緯度 ±90、経度 ±180）は範囲内として受け付け、復号したセルが元の点を含む
void test_boundary_values_accepted() {
    const std::string north_east = jp_geohash::geohash_encode(90.0, 180.0, 12);
    CHECK(north_east.size() == 12);
    const jp_geohash::GeohashPoint ne = jp_geohash::geohash_decode(north_east);
    CHECK(within(90.0, ne.latitude, ne.latitude_error));
    CHECK(within(180.0, ne.longitude, ne.longitude_error));

    const std::string south_west = jp_geohash::geohash_encode(-90.0, -180.0, 12);
    CHECK(south_west.size() == 12);
    const jp_geohash::GeohashPoint sw = jp_geohash::geohash_decode(south_west);
    CHECK(within(-90.0, sw.latitude, sw.latitude_error));
    CHECK(within(-180.0, sw.longitude, sw.longitude_error));
}

// 緯度・経度が範囲外、または NaN のときは std::invalid_argument を投げる
void test_out_of_range_coordinates() {
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(90.5, 0.0, 5); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(-90.1, 0.0, 5); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(0.0, 180.5, 5); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(0.0, -180.1, 5); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(std::nan(""), 0.0, 5); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(0.0, std::nan(""), 5); }));
}

// 文字数（精度）が 1 から 12 の範囲外なら std::invalid_argument を投げる
void test_out_of_range_precision() {
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(0.0, 0.0, 0); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_encode(0.0, 0.0, 13); }));
}

// 空の文字列、13 文字以上、文字表にない文字は std::invalid_argument を投げる
void test_invalid_decode_input() {
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_decode(""); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_decode("u4pruydqqvj41"); }));
    // a, i, l, o は文字表にない
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_decode("ezsa2"); }));
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_decode("ezsi2"); }));
    // 大文字は標準の小文字の文字表に含まれないので受け付けない
    CHECK(throws_invalid_argument([] { jp_geohash::geohash_decode("EZS42"); }));
}

// 日本語の別名が、英語名と同じ結果を返す
void test_japanese_alias() {
    CHECK(jp_geohash::ジオハッシュ_符号化(42.6, -5.6, 5) == jp_geohash::geohash_encode(42.6, -5.6, 5));
    const jp_geohash::GeohashPoint a = jp_geohash::ジオハッシュ_復号("ezs42");
    const jp_geohash::GeohashPoint b = jp_geohash::geohash_decode("ezs42");
    CHECK(a.latitude == b.latitude);
    CHECK(a.longitude == b.longitude);
    CHECK(a.latitude_error == b.latitude_error);
    CHECK(a.longitude_error == b.longitude_error);
}

}  // namespace

int main() {
    test_known_examples();
    test_random_roundtrip();
    test_error_shrinks_with_precision();
    test_boundary_values_accepted();
    test_out_of_range_coordinates();
    test_out_of_range_precision();
    test_invalid_decode_input();
    test_japanese_alias();

    std::printf("checks: %d, failures: %d\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
