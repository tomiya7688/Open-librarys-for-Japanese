// 検査の確認用。故意に不具合を含む。
// move 後の使用を含むプログラムです。clang-tidy の bugprone-use-after-move が検出することを確かめるために使います。
#include <iostream>
#include <string>
#include <utility>

// {
//   "責務": {"use_after_move": "std::string を移動した後に移動元を使う（move 後の使用を故意に作る）"},
//   "処理": ["文字列を用意する", "std::move で別の変数へ移す", "移動元の文字列を読む（故意の move 後の使用）"],
//   "引数": {"なし": ""},
//   "戻り値": {"なし": ""},
//   "副作用": {"標準出力": "移動元の内容を表示する"},
//   "補足": ["検査の確認用。故意に不具合を含む"]
// }
void use_after_move() {
    std::string source = "hello";
    std::string destination = std::move(source);
    std::cout << destination << std::endl;
    std::cout << source << std::endl;  // 故意に move 後の使用（bugprone-use-after-move）
}

// {
//   "責務": {"main": "move 後の使用を含む関数を呼ぶ"},
//   "処理": ["use_after_move を呼ぶ"],
//   "引数": {"なし": ""},
//   "戻り値": {"終了コード": "0"},
//   "補足": ["検査の確認用。故意に不具合を含む"]
// }
int main() {
    use_after_move();
    return 0;
}
