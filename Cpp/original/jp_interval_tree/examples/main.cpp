#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <exception>
#include <utility>
#include <vector>

#include "jp_interval_tree.hpp"

/*
{
  "責務": { "print_ids": "番号の列を 1 行の文字列として標準出力へ表示する" },
  "処理": [
    "角括弧で囲み、番号をカンマ区切りで表示する",
    "表示の最後に改行を出す"
  ],
  "引数": {
    "label": "行の先頭に表示する問い合わせの説明",
    "ids": "表示する区間の番号の列"
  },
  "戻り値": [],
  "副作用": { "標準出力": "説明と番号の列を 1 行に表示する" },
  "エラー": {},
  "補足": ["空の列は [] と表示する"]
}
*/
void print_ids(const char* label, const std::vector<std::size_t>& ids) {
    std::printf("%s: [", label);
    for (std::size_t i = 0; i < ids.size(); ++i) {
        if (i > 0) {
            std::printf(", ");
        }
        std::printf("%zu", ids[i]);
    }
    std::printf("]\n");
}

/*
{
  "責務": { "print_example": "半開区間の列から区間木を作り、点と区間の問い合わせの例を標準出力へ表示する" },
  "処理": [
    "区間の列を作り、区間木を構築する",
    "点 3 を含む区間の番号を表示する",
    "[3, 5) と重なる区間の番号を表示する",
    "日本語の別名（区間木・点を含む区間・重なる区間）でも同じ結果が得られることを表示する"
  ],
  "引数": {},
  "戻り値": [],
  "副作用": { "標準出力": "問い合わせの結果を表示する" },
  "エラー": {},
  "補足": ["区間は [lo, hi) で、hi は含まない"]
}
*/
void print_example() {
    // 半開区間 [lo, hi) の列。添字が区間の番号になる
    const std::vector<std::pair<std::int64_t, std::int64_t>> intervals = {
        {0, 4}, {2, 6}, {7, 9}, {5, 8}};
    const jp_interval_tree::interval_tree tree(intervals);

    print_ids("point 3", tree.query_point(3));
    print_ids("overlap [3, 5)", tree.query_overlap(3, 5));
    print_ids("point 4 (hi は含まない)", tree.query_point(4));

    // 日本語の別名でも同じ結果になる
    const jp_interval_tree::interval_tree 木 = jp_interval_tree::区間木(intervals);
    print_ids("点を含む区間 3", jp_interval_tree::点を含む区間(木, 3));
    print_ids("重なる区間 [3, 5)", jp_interval_tree::重なる区間(木, 3, 5));
}

/*
{
  "責務": { "main": "例を実行し、例外が起きたら標準エラーへ表示して終了コードを返す" },
  "処理": [
    "print_example を呼ぶ",
    "std::exception を捕まえたら、メッセージを標準エラーへ表示して 1 を返す"
  ],
  "引数": {},
  "戻り値": { "status": "正常終了なら 0、例外があれば 1" },
  "副作用": { "標準エラー": "例外のメッセージを表示する（例外時のみ）" },
  "エラー": {
    "std::exception": "区間の構築や問い合わせで例外が起きた場合（捕まえて終了コード 1 にする）"
  },
  "補足": []
}
*/
int main() {
    try {
        print_example();
    } catch (const std::exception& e) {
        std::fprintf(stderr, "error: %s\n", e.what());
        return 1;
    }
    return 0;
}
