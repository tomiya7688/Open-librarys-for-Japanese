#include <cstdio>
#include <string>

#include "jp_geohash.hpp"

/*
{
  "責務": { "print_point": "ジオハッシュの符号化と復号の結果を、標準出力へ表示する" },
  "処理": [
    "緯度・経度と文字数から、ジオハッシュ文字列を符号化する",
    "文字列を復号し、中心点と誤差の半幅を表示する"
  ],
  "引数": {
    "latitude": "対象の緯度（度）",
    "longitude": "対象の経度（度）",
    "precision": "ジオハッシュの文字数"
  },
  "戻り値": {},
  "副作用": { "標準出力": "ハッシュ文字列と復号結果を表示する" },
  "エラー": {},
  "補足": ["範囲外の入力は std::invalid_argument が投げられるため、ここでは呼び出し側で正しい値を渡す"]
}
*/
void print_point(double latitude, double longitude, std::size_t precision) {
    // 緯度・経度を文字数 precision のジオハッシュにする
    const std::string hash = jp_geohash::ジオハッシュ_符号化(latitude, longitude, precision);
    std::printf("hash: %s\n", hash.c_str());
    // 文字列から中心点と誤差の半幅を得る
    const jp_geohash::GeohashPoint p = jp_geohash::ジオハッシュ_復号(hash);
    std::printf("center: lat=%.6f lon=%.6f\n", p.latitude, p.longitude);
    std::printf("error:  lat=+-%.6f lon=+-%.6f\n", p.latitude_error, p.longitude_error);
}

int main() {
    // 東京駅付近の座標を 9 文字で符号化する
    print_point(35.681236, 139.767125, 9);
    // 公開された例の座標を 5 文字で符号化する
    print_point(42.6, -5.6, 5);
    return 0;
}
