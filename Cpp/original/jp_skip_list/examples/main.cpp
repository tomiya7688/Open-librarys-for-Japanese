#include "jp_skip_list.hpp"

#include <cstdio>
#include <string>

/*
{
  "責務": { "main": "skip_list の基本的な使い方を表示する" },
  "処理": [
    "整数キーの辞書に値を挿入する",
    "検索と置き換えを行う",
    "削除してから、昇順の内容を表示する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0" },
  "副作用": { "標準出力": "辞書の内容を表示する" },
  "補足": []
}
*/
int main() {
    jp_skip_list::skip_list<int, std::string> dict(42);

    dict.insert(30, "さんじゅう");
    dict.insert(10, "じゅう");
    dict.insert(20, "にじゅう");

    // 同じキーへの挿入は値の置き換えになり、false を返す
    const bool replaced = !dict.insert(20, "はたち");
    std::printf("置き換え: %s\n", replaced ? "はい" : "いいえ");

    if (const std::string* v = dict.find(20)) {
        std::printf("20 の値: %s\n", v->c_str());
    }

    dict.erase(10);

    std::printf("件数: %zu\n", dict.size());
    dict.for_each([](const int& k, const std::string& v) {
        std::printf("%d: %s\n", k, v.c_str());
    });
    return 0;
}
