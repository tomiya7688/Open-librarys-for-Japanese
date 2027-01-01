#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

#include "jp_bktree.hpp"

/*
{
  "責務": { "print_matches": "語の集合から、問い合わせに近い語を BK 木で探して表示する" },
  "処理": [
    "語を BK 木へ順に追加する",
    "問い合わせと閾値で検索する",
    "見つかった語を 1 行ずつ、編集距離とともに表示する"
  ],
  "引数": {
    "words": "木へ登録する語の列",
    "query": "誤字を含むかもしれない問い合わせの語",
    "threshold": "許す編集距離の上限"
  },
  "戻り値": {},
  "副作用": { "標準出力": "見つかった語と編集距離を表示する" },
  "エラー": {},
  "補足": ["表示の距離は jp_bktree::levenshtein_distance で求め、検索結果の確認に使う"]
}
*/
void print_matches(const std::vector<std::string>& words, const std::string& query, int threshold) {
    jp_bktree::BkTree tree = jp_bktree::BK木_作成();
    for (const std::string& w : words) {
        jp_bktree::BK木_追加(tree, w);
    }
    std::printf("query: %s (threshold %d)\n", query.c_str(), threshold);
    // 閾値以下の語を辞書順に取り出す
    for (const std::string& hit : jp_bktree::BK木_検索(tree, query, threshold)) {
        std::printf("  %s\t(distance %zu)\n", hit.c_str(), jp_bktree::levenshtein_distance(query, hit));
    }
}

int main() {
    const std::vector<std::string> words = {"東京", "京都", "大阪", "東京都", "名古屋", "札幌"};
    // 「東京府」は「東京都」の誤字を想定した問い合わせ
    print_matches(words, "東京府", 1);
    print_matches(words, "大坂", 1);
    return 0;
}
