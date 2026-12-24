#include "jp_lz77.hpp"

#include <exception>
#include <iostream>
#include <string>
#include <vector>

/*
{
  "責務": { "main": "圧縮と復元の使い方を示す例を表示する" },
  "処理": [
    "日本語を含む入力を圧縮する",
    "符号語の数と各符号語を表示する",
    "復元して元の文字列と一致するかを表示する"
  ],
  "引数": {},
  "戻り値": { "exit_code": "常に 0（例外が出た場合は 1）" },
  "副作用": { "標準出力": "圧縮結果と復元結果を表示する" },
  "エラー": { "std::exception": "圧縮か復元で例外が出たとき、標準エラーに表示して 1 を返す" },
  "補足": ["window を省略すると 4096 になる"]
}
*/
int main() {
    try {
        // 繰り返しの多い入力（UTF-8 の日本語）
        const std::string input = "吾輩は猫である。吾輩は猫である。名前はまだ無い。";

        // 窓の大きさを省略して圧縮する
        const std::vector<lz77::token> tokens = lz77::compress(input);

        std::cout << "入力のバイト数: " << input.size() << "\n";
        std::cout << "符号語の数: " << tokens.size() << "\n";
        for (const lz77::token& t : tokens) {
            // 距離・長さ・次の文字（バイト値）を表示する
            std::cout << "(" << t.distance << ", " << t.length << ", "
                      << static_cast<int>(static_cast<unsigned char>(t.next)) << ")\n";
        }

        // 符号語から元のバイト列に戻す
        const std::string restored = lz77::decompress(tokens);
        std::cout << "復元の一致: " << (restored == input ? "はい" : "いいえ") << "\n";
        return restored == input ? 0 : 1;
    } catch (const std::exception& e) {
        std::cerr << "エラー: " << e.what() << "\n";
        return 1;
    }
}
