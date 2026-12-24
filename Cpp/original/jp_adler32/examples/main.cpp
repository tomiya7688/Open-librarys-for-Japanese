#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_adler32.hpp"

/*
{
  "責務": { "main": "jp_adler32 の使い方を示す例を実行し、結果を表示する" },
  "処理": [
    "一括でバイト列の Adler-32 を求めて表示する",
    "データを分けて adler32_update で続けて計算し、一括の結果と同じことを表示する",
    "日本語の別名 アドラー32 と アドラー32更新 を使って同じ値を求める"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "求めた値を 16 進数で表示する" },
  "エラー": {},
  "補足": ["例外は投げない。空入力の値は 1"]
}
*/
int main() {
    const std::string_view text = "Wikipedia";

    // 一括で計算する
    const std::uint32_t whole = jp_adler32::adler32(text);
    std::printf("adler32(\"Wikipedia\") = 0x%08X\n", static_cast<unsigned>(whole));

    // 前半と後半に分けて続けて計算すると、一括の結果と同じになる
    const std::uint32_t head = jp_adler32::adler32_update(1U, text.substr(0, 4));
    const std::uint32_t split = jp_adler32::adler32_update(head, text.substr(4));
    std::printf("分割して更新 = 0x%08X（一括と %s）\n", static_cast<unsigned>(split),
                split == whole ? "一致" : "不一致");

    // 空入力の値は 1
    std::printf("空入力 = %u\n", static_cast<unsigned>(jp_adler32::adler32(std::string_view())));

    // 日本語の別名を使う
    const std::uint32_t alias = jp_adler32::アドラー32(text);
    const std::uint32_t alias_split = jp_adler32::アドラー32更新(jp_adler32::アドラー32更新(1U, text.substr(0, 4)), text.substr(4));
    std::printf("アドラー32 = 0x%08X, アドラー32更新で分割 = 0x%08X\n", static_cast<unsigned>(alias),
                static_cast<unsigned>(alias_split));
    return 0;
}
