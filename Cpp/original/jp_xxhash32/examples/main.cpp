#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>

#include "jp_xxhash32.hpp"

/*
{
  "責務": { "print_hash": "バイト列と seed のハッシュ値を 1 行に表示する" },
  "処理": [
    "jp_xxhash32::xxhash32 で値を計算する",
    "入力の文字列、seed、16 進のハッシュ値を標準出力へ表示する"
  ],
  "引数": {
    "text": "ハッシュする文字列",
    "seed": "ハッシュの初期値"
  },
  "戻り値": {},
  "副作用": { "標準出力": "入力、seed、ハッシュ値を 1 行で表示する" },
  "エラー": {},
  "補足": ["日本語の別名 xxハッシュ32 でも同じ値が得られる"]
}
*/
void print_hash(std::string_view text, std::uint32_t seed) {
    // 文字列のバイト列からハッシュ値を求める
    const std::uint32_t hash = jp_xxhash32::xxhash32(text, seed);
    std::printf("text: \"%.*s\", seed: %u, hash: 0x%08X\n",
                static_cast<int>(text.size()), text.data(), static_cast<unsigned int>(seed),
                static_cast<unsigned int>(hash));
}

/*
{
  "責務": { "main": "xxhash32 の使い方の例を表示する" },
  "処理": [
    "空入力、短い入力、長い入力について、seed 0 と別の seed の値を表示する",
    "日本語の別名 xxハッシュ32 の結果も表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "ハッシュ値の例を表示する" },
  "エラー": {},
  "補足": []
}
*/
int main() {
    print_hash(std::string_view{}, 0U);
    print_hash("abc", 0U);
    print_hash("abc", 99U);
    print_hash("The quick brown fox jumps over the lazy dog", 0U);

    // 日本語の別名は同じ値を返す
    const std::string text = "こんにちは、世界";
    const std::uint32_t by_alias = jp_xxhash32::xxハッシュ32(text, 7U);
    std::printf("xxハッシュ32 of \"%s\" with seed 7: 0x%08X\n", text.c_str(),
                static_cast<unsigned int>(by_alias));
    return 0;
}
