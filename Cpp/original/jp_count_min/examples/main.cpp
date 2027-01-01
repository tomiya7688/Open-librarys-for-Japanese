#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_count_min.hpp"

/*
{
  "責務": { "print_counts": "語の列を Count-Min Sketch に数え、各語の推定回数を表示する" },
  "処理": [
    "幅と深さを指定して空のスケッチを作る",
    "各語を 1 回ずつ加算する",
    "重複のない語ごとに推定回数を求め、真の回数と並べて表示する"
  ],
  "引数": {
    "words": "数える語の列"
  },
  "戻り値": {},
  "副作用": { "標準出力": "語ごとの推定回数と真の回数を表示する" },
  "エラー": {},
  "補足": ["推定回数は真の回数以上になるため、表示で両者を比べられる"]
}
*/
void print_counts(const std::vector<std::string>& words) {
    // 幅 64、深さ 4 のスケッチ（例として小さくし、衝突が起こる様子を見せる）
    jp_count_min::CountMin sketch = jp_count_min::カウントミン_作成(64, 4);
    for (const std::string& w : words) {
        jp_count_min::カウントミン_加算(sketch, w);
    }
    // 表示の順序を決めるため、重複を除いた語を先頭から順に処理する
    std::vector<std::string> seen;
    for (const std::string& w : words) {
        bool known = false;
        for (const std::string& s : seen) {
            if (s == w) {
                known = true;
                break;
            }
        }
        if (known) {
            continue;
        }
        seen.push_back(w);
        std::size_t real = 0;
        for (const std::string& x : words) {
            if (x == w) {
                ++real;
            }
        }
        std::printf("%s\testimate=%llu\treal=%zu\n", w.c_str(),
                    static_cast<unsigned long long>(jp_count_min::count_min_estimate(sketch, w)), real);
    }
}

int main() {
    print_counts({"りんご", "みかん", "りんご", "ぶどう", "りんご", "みかん"});
    return 0;
}
