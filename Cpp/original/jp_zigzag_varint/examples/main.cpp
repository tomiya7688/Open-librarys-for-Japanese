#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

#include "jp_zigzag_varint.hpp"

/*
{
  "責務": { "main": "ZigZag と可変長整数の使い方の例を、標準出力へ表示する" },
  "処理": [
    "負の値を含む整数の列を ZigZag で符号なしへ写し、16 進数で表示する",
    "符号なしの列を LEB128 のバイト列へ符号化し、表示する",
    "バイト列を個数を指定して復号し、元の列に戻ったことを表示する",
    "日本語の別名（ジグザグ符号化など）でも同じ結果になることを表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "符号化と復号の結果を表示する" },
  "エラー": {},
  "補足": ["入力が不正な場合は std::invalid_argument が投げられるため、本番のコードでは捕まえる"]
}
*/
int main() {
    namespace zv = jp_zigzag_varint;

    // 負の値を含む符号付きの値
    const std::vector<std::int64_t> signed_values = {0, -1, 1, -2, 300, -300};
    std::vector<std::uint64_t> zigzagged;
    for (const std::int64_t v : signed_values) {
        // ZigZag で小さい絶対値ほど小さい符号なしの値にする
        const std::uint64_t u = zv::zigzag_encode(v);
        zigzagged.push_back(u);
        std::printf("zigzag_encode(%lld) = %llu\n", static_cast<long long>(v), static_cast<unsigned long long>(u));
    }

    // 連結した LEB128 のバイト列（区切りは持たない）
    const std::vector<std::uint8_t> bytes = zv::varint_encode(zigzagged);
    std::printf("bytes: %zu\n", bytes.size());
    for (const std::uint8_t b : bytes) {
        std::printf("%02X ", static_cast<unsigned int>(b));
    }
    std::printf("\n");

    // 個数を指定して元の値を取り出す
    const std::vector<std::uint64_t> decoded = zv::varint_decode(bytes, zigzagged.size());
    bool same = decoded.size() == zigzagged.size();
    for (std::size_t i = 0; same && i < decoded.size(); ++i) {
        same = zv::zigzag_decode(decoded[i]) == signed_values[i];
    }
    std::printf("roundtrip: %s\n", same ? "ok" : "ng");

    // 日本語の別名で同じ結果になる
    const std::vector<std::uint8_t> bytes_ja = zv::可変長整数符号化(zigzagged);
    std::printf("alias match: %s\n", (bytes_ja == bytes && zv::ジグザグ復号(zigzagged[4]) == 300) ? "yes" : "no");
    return 0;
}
